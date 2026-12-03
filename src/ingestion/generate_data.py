import argparse
import csv
import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from .config import PROJECT_ROOT, load_config
from .customer_generator import generate_customers
from .order_generator import generate_orders
from .state_manager import GeneratorState, load_state, save_state


def atomic_write(path: Path, writer) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=path.parent,
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)

            writer(file)

            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, path)

    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def write_customers(
    customers: list[dict],
    path: Path,
) -> None:

    if not customers:
        raise ValueError("Customer dataset cannot be empty")

    def writer(file):
        csv_writer = csv.DictWriter(
            file,
            fieldnames=list(customers[0].keys()),
        )

        csv_writer.writeheader()
        csv_writer.writerows(customers)

    atomic_write(path, writer)


def read_customers(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError("Customer snapshot missing. Run initial load first.")

    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def write_orders(
    orders: list[dict],
    directory: Path,
    batch_id: int,
    records_per_file: int,
) -> list[Path]:

    files = []

    for offset in range(0, len(orders), records_per_file):
        chunk = orders[offset : offset + records_per_file]

        file_number = offset // records_per_file + 1

        path = directory / (f"orders_{batch_id:08d}_{file_number:04d}.json")

        content = "".join(
            json.dumps(order, ensure_ascii=False) + "\n" for order in chunk
        )

        if path.exists():
            if path.read_text(encoding="utf-8") != content:
                raise RuntimeError(f"Conflicting existing order file: {path}")
        else:
            atomic_write(
                path,
                lambda file, content=content: file.write(content)
            )

        files.append(path)

    return files


def run_generation(
    mode: str,
    config: dict,
    count: int | None = None,
) -> dict:

    if mode not in {"initial", "incremental"}:
        raise ValueError(f"Unsupported mode: {mode}")

    if count is not None and count <= 0:
        raise ValueError("Order count must be positive")

    storage = config["storage"]["local"]

    customer_path = PROJECT_ROOT / storage["customers"] / "customers.csv"

    orders_directory = PROJECT_ROOT / storage["orders"]

    state_path = PROJECT_ROOT / storage["state"]

    pending_path = state_path.with_name("pending_batch.json")

    state = load_state(state_path)

    base_seed = config["generation"]["seed"]

    if mode == "initial":
        if state.last_batch_id != 0:
            raise RuntimeError(
                "Initial generation already completed. Use incremental mode."
            )

        order_count = count if count is not None else config["orders"]["initial_count"]

    else:
        if state.last_batch_id == 0:
            raise RuntimeError("Run initial generation first.")

        order_count = (
            count if count is not None else config["orders"]["incremental_count"]
        )

    batch_id = state.last_batch_id + 1

    # Persist batch parameters before generating files.
    if pending_path.exists():
        pending = json.loads(pending_path.read_text(encoding="utf-8"))

        if pending["batch_id"] <= state.last_batch_id:
            pending_path.unlink()
            pending = None

    else:
        pending = None

    if pending is not None:
        if (
            pending["batch_id"] != batch_id
            or pending["mode"] != mode
            or pending["order_count"] != order_count
            or pending["config"] != config
        ):
            raise RuntimeError(
                "Pending batch exists. Retry using "
                "the original mode, count and configuration."
            )

    else:
        reference_timestamp = (
            config["generation"]["reference_timestamp"]
            if mode == "initial"
            else datetime.now(UTC).isoformat()
        )

        pending = {
            "batch_id": batch_id,
            "mode": mode,
            "order_count": order_count,
            "reference_timestamp": reference_timestamp,
            "config": config,
        }

        atomic_write(
            pending_path,
            lambda file: json.dump(pending, file, indent=2),
        )

    if mode == "initial":
        customers = generate_customers(
            config=config,
            start_id=1,
            count=config["customers"]["initial_count"],
            seed=base_seed,
        )

        write_customers(customers, customer_path)

        last_customer_id = len(customers)

    else:
        customers = read_customers(customer_path)

        last_customer_id = state.last_customer_id

    reference_time = datetime.fromisoformat(
        pending["reference_timestamp"]
    )

    orders = generate_orders(
        config=config,
        customers=customers,
        start_id=state.last_order_id + 1,
        count=order_count,
        seed=base_seed + batch_id,
        incremental=(mode == "incremental"),
        reference_time=reference_time,
    )

    order_files = write_orders(
        orders=orders,
        directory=orders_directory,
        batch_id=batch_id,
        records_per_file=config["orders"]["records_per_file"],
    )

    new_state = GeneratorState(
        last_customer_id=last_customer_id,
        last_order_id=state.last_order_id + len(orders),
        last_batch_id=batch_id,
    )

    save_state(new_state, state_path)

    pending_path.unlink(missing_ok=True)

    return {
        "mode": mode,
        "batch_id": batch_id,
        "customer_count": len(customers),
        "generated_orders": len(orders),
        "total_orders": new_state.last_order_id,
        "order_files": [str(path) for path in order_files],
        "status": "SUCCESS",
    }


def main() -> None:

    parser = argparse.ArgumentParser(description="Retail synthetic data generator")

    parser.add_argument(
        "--mode",
        choices=["initial", "incremental"],
        required=True,
    )

    parser.add_argument(
        "--count",
        type=int,
        help="Override the configured order count",
    )

    args = parser.parse_args()

    summary = run_generation(
        mode=args.mode,
        config=load_config(),
        count=args.count,
    )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

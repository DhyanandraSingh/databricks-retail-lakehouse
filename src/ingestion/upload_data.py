import argparse
import hashlib
import json
from pathlib import Path

from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import NotFound

from .config import PROJECT_ROOT, load_config
from .state_manager import load_state


def calculate_checksum(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def remote_checksum(
    client: WorkspaceClient,
    remote_path: str,
) -> str | None:

    try:
        response = client.files.download(remote_path)

        with response.contents as stream:
            return calculate_checksum(stream.read())

    except NotFound:
        return None


def upload_file(
    client: WorkspaceClient,
    local_path: Path,
    remote_path: str,
    overwrite: bool = False,
) -> str:

    local_hash = calculate_checksum(local_path.read_bytes())

    remote_hash = remote_checksum(
        client,
        remote_path,
    )

    if remote_hash == local_hash:
        return "SKIPPED"

    if remote_hash is not None and not overwrite:
        raise RuntimeError(f"Conflicting remote file: {remote_path}")

    with local_path.open("rb") as file:
        client.files.upload(
            remote_path,
            file,
            overwrite=overwrite,
        )

    if remote_checksum(client, remote_path) != local_hash:
        raise RuntimeError(f"Checksum verification failed: {remote_path}")

    return "UPLOADED"


def run_upload(
    config: dict,
    dataset: str = "all",
) -> dict:

    storage = config["storage"]

    local = storage["local"]
    remote = storage["databricks"]

    state_path = PROJECT_ROOT / local["state"]

    state = load_state(state_path)

    if state.last_batch_id == 0:
        raise RuntimeError("Generate the initial dataset before uploading.")

    client = WorkspaceClient(profile=remote["profile"])

    volume_path = f"/Volumes/{remote['catalog']}/{remote['schema']}/{remote['volume']}"

    summary = {
        "uploaded": 0,
        "skipped": 0,
        "files": [],
    }

    def process_file(
        local_path: Path,
        remote_path: str,
        overwrite: bool = False,
    ) -> None:

        status = upload_file(
            client,
            local_path,
            remote_path,
            overwrite,
        )

        summary[status.lower()] += 1

        summary["files"].append(
            {
                "file": local_path.name,
                "status": status,
                "destination": remote_path,
            }
        )

    if dataset in {"all", "customers"}:
        customer_path = PROJECT_ROOT / local["customers"] / "customers.csv"

        customer_directory = f"{volume_path}/customers"

        client.files.create_directory(customer_directory)

        process_file(
            customer_path,
            f"{customer_directory}/customers.csv",
            overwrite=True,
        )

    if dataset in {"all", "orders"}:
        orders_directory = f"{volume_path}/orders"

        client.files.create_directory(orders_directory)

        local_directory = PROJECT_ROOT / local["orders"]

        for path in sorted(local_directory.glob("orders_*.json")):
            batch_id = int(path.stem.split("_")[1])

            # Do not upload uncommitted generation batches.
            if batch_id > state.last_batch_id:
                continue

            process_file(
                path,
                f"{orders_directory}/{path.name}",
                overwrite=False,
            )

    summary["status"] = "SUCCESS"

    return summary


def main() -> None:

    parser = argparse.ArgumentParser(
        description="Upload synthetic retail data to Databricks"
    )

    parser.add_argument(
        "--dataset",
        choices=["all", "customers", "orders"],
        default="all",
    )

    args = parser.parse_args()

    summary = run_upload(
        config=load_config(),
        dataset=args.dataset,
    )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

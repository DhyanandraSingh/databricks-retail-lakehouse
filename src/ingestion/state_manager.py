import json
import os
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class GeneratorState:
    last_customer_id: int = 0
    last_order_id: int = 0
    last_batch_id: int = 0

    def validate(self) -> None:
        for name, value in asdict(self).items():
            if type(value) is not int or value < 0:
                raise ValueError(f"Invalid state value: {name}")


def load_state(state_path: str | Path) -> GeneratorState:
    path = Path(state_path)

    if not path.exists():
        return GeneratorState()

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    state = GeneratorState(**data)
    state.validate()

    return state


def save_state(
    state: GeneratorState,
    state_path: str | Path,
) -> None:
    state.validate()

    path = Path(state_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)

            json.dump(asdict(state), file, indent=2)

            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, path)

    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()

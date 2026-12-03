import pytest

from src.ingestion.state_manager import (
    GeneratorState,
    load_state,
    save_state,
)


def test_missing_state(tmp_path):
    assert load_state(tmp_path / "state.json") == GeneratorState()


def test_state_persistence(tmp_path):
    path = tmp_path / "state.json"

    state = GeneratorState(
        last_customer_id=100,
        last_order_id=1000,
        last_batch_id=1,
    )

    save_state(state, path)

    assert load_state(path) == state


def test_invalid_state(tmp_path):
    state = GeneratorState(last_order_id=-1)

    with pytest.raises(ValueError):
        save_state(state, tmp_path / "state.json")


def test_state_replacement(tmp_path):
    path = tmp_path / "state.json"

    save_state(GeneratorState(last_order_id=100), path)
    save_state(GeneratorState(last_order_id=200), path)

    assert load_state(path).last_order_id == 200

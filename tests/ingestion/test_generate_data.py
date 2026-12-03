import json
from pathlib import Path

import pytest

from src.ingestion import generate_data
from src.ingestion.state_manager import load_state


def test_initial_generation(config):
    result = generate_data.run_generation("initial", config)

    assert result["customer_count"] == 10
    assert result["generated_orders"] == 100
    assert len(result["order_files"]) == 4


def test_incremental_generation(config):
    generate_data.run_generation("initial", config)

    result = generate_data.run_generation("incremental", config)

    assert result["batch_id"] == 2
    assert result["generated_orders"] == 20
    assert result["total_orders"] == 120

    directory = Path(config["storage"]["local"]["orders"])

    order_ids = [
        json.loads(line)["order_id"]
        for path in directory.glob("*.json")
        for line in path.read_text(encoding="utf-8").splitlines()
    ]

    assert len(order_ids) == 120
    assert len(set(order_ids)) == 120


def test_repeated_initial_generation(config):
    generate_data.run_generation("initial", config)

    with pytest.raises(RuntimeError):
        generate_data.run_generation("initial", config)


def test_incremental_without_initial(config):
    with pytest.raises(RuntimeError):
        generate_data.run_generation("incremental", config)


def test_incomplete_batch_recovery(config, monkeypatch):
    original_save_state = generate_data.save_state

    def simulate_failure(*args, **kwargs):
        raise RuntimeError("Simulated state update failure")

    monkeypatch.setattr(
        generate_data,
        "save_state",
        simulate_failure,
    )

    with pytest.raises(RuntimeError):
        generate_data.run_generation("initial", config)

    state_path = Path(config["storage"]["local"]["state"])

    assert load_state(state_path).last_batch_id == 0

    assert state_path.with_name("pending_batch.json").exists()

    monkeypatch.setattr(
        generate_data,
        "save_state",
        original_save_state,
    )

    result = generate_data.run_generation("initial", config)

    assert result["total_orders"] == 100
    assert result["batch_id"] == 1
    assert not state_path.with_name("pending_batch.json").exists()

    directory = Path(config["storage"]["local"]["orders"])

    assert len(list(directory.glob("*.json"))) == 4

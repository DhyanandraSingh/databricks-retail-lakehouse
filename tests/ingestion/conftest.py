import pytest

from src.ingestion.config import load_config
from src.ingestion.customer_generator import generate_customers


@pytest.fixture
def config(tmp_path):
    config = load_config()

    config["customers"]["initial_count"] = 10
    config["orders"]["initial_count"] = 100
    config["orders"]["incremental_count"] = 20
    config["orders"]["records_per_file"] = 25

    config["storage"]["local"] = {
        "customers": str(tmp_path / "customers"),
        "orders": str(tmp_path / "orders"),
        "state": str(tmp_path / "state" / "state.json"),
    }

    return config


@pytest.fixture
def customers(config):
    return generate_customers(config, 1, 10, 42)

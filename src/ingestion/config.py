from datetime import datetime
from math import isclose
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "synthetic_data.yaml"


def validate_weights(weights: dict, name: str) -> None:
    if not weights:
        raise ValueError(f"{name} cannot be empty")

    if any(weight < 0 for weight in weights.values()):
        raise ValueError(f"{name} cannot contain negative weights")

    if not isclose(sum(weights.values()), 1.0):
        raise ValueError(f"{name} weights must sum to 1.0")


def validate_config(config: dict) -> None:
    required_sections = {
        "project",
        "generation",
        "customers",
        "orders",
        "storage",
    }

    missing = required_sections - config.keys()

    if missing:
        raise ValueError(f"Missing configuration sections: {missing}")

    customers = config["customers"]
    orders = config["orders"]
    generation = config["generation"]

    positive_values = {
        "customers.initial_count": customers["initial_count"],
        "customers.id_padding": customers["id_padding"],
        "customers.registration_history_days": customers["registration_history_days"],
        "orders.initial_count": orders["initial_count"],
        "orders.incremental_count": orders["incremental_count"],
        "orders.records_per_file": orders["records_per_file"],
        "orders.id_padding": orders["id_padding"],
        "orders.history_days": orders["history_days"],
    }

    for name, value in positive_values.items():
        if type(value) is not int or value <= 0:
            raise ValueError(f"{name} must be a positive integer")

    validate_weights(customers["statuses"], "Customer statuses")
    validate_weights(orders["statuses"], "Order statuses")
    validate_weights(orders["payment_methods"], "Payment methods")

    category_weights = {
        name: details["weight"] for name, details in orders["categories"].items()
    }

    validate_weights(category_weights, "Product categories")

    for name, category in orders["categories"].items():
        if not 0 < category["min_price"] <= category["max_price"]:
            raise ValueError(f"Invalid price range for {name}")

    quantity = orders["quantity"]

    if not 0 < quantity["min"] <= quantity["max"]:
        raise ValueError("Invalid quantity range")

    discount = orders["discount"]

    if not (0 <= discount["min_percentage"] <= discount["max_percentage"] <= 100):
        raise ValueError("Invalid discount percentage range")

    if generation["timezone"] != "UTC":
        raise ValueError("Only UTC timezone is supported")

    timestamp = datetime.fromisoformat(generation["reference_timestamp"])

    if timestamp.utcoffset() is None:
        raise ValueError("Reference timestamp must include timezone")


def load_config(
    config_path: str | Path = DEFAULT_CONFIG_PATH,
) -> dict:
    path = Path(config_path)

    if not path.is_absolute():
        path = PROJECT_ROOT / path

    with path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise TypeError("Configuration must be a YAML mapping")

    validate_config(config)

    return config

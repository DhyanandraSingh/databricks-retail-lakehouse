import pytest

from src.ingestion.config import validate_config


def test_valid_config(config):
    validate_config(config)


def test_invalid_customer_count(config):
    config["customers"]["initial_count"] = -1

    with pytest.raises(ValueError):
        validate_config(config)


def test_invalid_weights(config):
    config["orders"]["payment_methods"]["UPI"] = 0.90

    with pytest.raises(ValueError):
        validate_config(config)


def test_invalid_price_range(config):
    config["orders"]["categories"]["Grocery"]["min_price"] = 99999

    with pytest.raises(ValueError):
        validate_config(config)


def test_invalid_discount(config):
    config["orders"]["discount"]["max_percentage"] = 120

    with pytest.raises(ValueError):
        validate_config(config)

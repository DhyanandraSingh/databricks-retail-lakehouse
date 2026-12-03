from datetime import datetime
from decimal import Decimal

from src.ingestion.customer_generator import generate_customers
from src.ingestion.order_generator import generate_orders


def test_customer_count(customers):
    assert len(customers) == 10


def test_unique_customer_ids(customers):
    assert len({c["customer_id"] for c in customers}) == 10


def test_unique_customer_emails(customers):
    assert len({c["email"] for c in customers}) == 10


def test_customer_reproducibility(config):
    assert generate_customers(config, 1, 10, 42) == generate_customers(
        config, 1, 10, 42
    )


def test_order_count(config, customers):
    orders = generate_orders(config, customers, 1, 100, 43)

    assert len(orders) == 100


def test_unique_order_ids(config, customers):
    orders = generate_orders(config, customers, 1, 100, 43)

    assert len({o["order_id"] for o in orders}) == 100


def test_referential_integrity(config, customers):
    orders = generate_orders(config, customers, 1, 100, 43)

    customer_ids = {c["customer_id"] for c in customers}

    assert all(o["customer_id"] in customer_ids for o in orders)


def test_financial_calculations(config, customers):
    orders = generate_orders(config, customers, 1, 100, 43)

    for order in orders:
        gross = Decimal(order["unit_price"]) * order["quantity"]
        discount = Decimal(order["discount_amount"])
        net = Decimal(order["order_amount"])

        assert 0 <= discount <= gross
        assert net == gross - discount


def test_order_timestamp(config, customers):
    orders = generate_orders(config, customers, 1, 100, 43)

    registration_dates = {c["customer_id"]: c["registration_date"] for c in customers}

    for order in orders:
        order_date = datetime.fromisoformat(order["order_timestamp"]).date()

        registration_date = datetime.fromisoformat(
            registration_dates[order["customer_id"]]
        ).date()

        assert order_date >= registration_date


def test_order_reproducibility(config, customers):
    assert generate_orders(config, customers, 1, 100, 43) == generate_orders(
        config, customers, 1, 100, 43
    )

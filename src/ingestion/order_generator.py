import random
from datetime import UTC, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

MONEY_PRECISION = Decimal("0.01")


def round_money(value: Decimal) -> Decimal:
    return value.quantize(
        MONEY_PRECISION,
        rounding=ROUND_HALF_UP,
    )


def weighted_choice(rng: random.Random, values: dict) -> str:
    return rng.choices(
        list(values),
        weights=list(values.values()),
        k=1,
    )[0]


def generate_orders(
    config: dict,
    customers: list[dict],
    start_id: int,
    count: int,
    seed: int,
    incremental: bool = False,
    reference_time: datetime | None = None,
) -> list[dict]:

    if not customers:
        raise ValueError("Customers are required to generate orders")

    settings = config["orders"]

    rng = random.Random(seed)

    if reference_time is None:
        reference_time = datetime.fromisoformat(
            config["generation"]["reference_timestamp"]
        )

    if reference_time.utcoffset() is None:
        raise ValueError("Reference time must include timezone")

    reference_time = reference_time.astimezone(UTC)

    categories = settings["categories"]

    category_weights = {name: details["weight"] for name, details in categories.items()}

    orders = []

    for order_number in range(start_id, start_id + count):
        customer = rng.choice(customers)

        category = weighted_choice(rng, category_weights)

        category_config = categories[category]

        quantity = rng.randint(
            settings["quantity"]["min"],
            settings["quantity"]["max"],
        )

        min_price = int(Decimal(str(category_config["min_price"])) * 100)

        max_price = int(Decimal(str(category_config["max_price"])) * 100)

        unit_price = round_money(Decimal(rng.randint(min_price, max_price)) / 100)

        gross_amount = unit_price * quantity

        discount_percentage = Decimal(
            rng.randint(
                settings["discount"]["min_percentage"],
                settings["discount"]["max_percentage"],
            )
        )

        discount_amount = round_money(gross_amount * discount_percentage / 100)

        order_amount = round_money(gross_amount - discount_amount)

        registration_time = datetime.fromisoformat(
            customer["registration_date"]
        ).replace(tzinfo=UTC)

        history_days = 1 if incremental else settings["history_days"]

        earliest_order_time = max(
            registration_time,
            reference_time - timedelta(days=history_days),
        )

        if earliest_order_time > reference_time:
            raise ValueError("Customer registration is after reference time")

        available_seconds = int((reference_time - earliest_order_time).total_seconds())

        order_timestamp = earliest_order_time + timedelta(
            seconds=rng.randint(0, available_seconds)
        )

        order_id = f"{settings['id_prefix']}{order_number:0{settings['id_padding']}d}"

        order = {
            "order_id": order_id,
            "customer_id": customer["customer_id"],
            "order_timestamp": order_timestamp.isoformat(),
            "product_category": category,
            "quantity": quantity,
            "unit_price": str(unit_price),
            "discount_amount": str(discount_amount),
            "order_amount": str(order_amount),
            "currency": settings["currency"],
            "payment_method": weighted_choice(
                rng,
                settings["payment_methods"],
            ),
            "order_status": weighted_choice(
                rng,
                settings["statuses"],
            ),
        }

        orders.append(order)

    return orders

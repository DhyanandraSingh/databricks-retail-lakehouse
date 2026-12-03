import random
from datetime import UTC, datetime, timedelta

from faker import Faker


def generate_customers(
    config: dict,
    start_id: int,
    count: int,
    seed: int,
) -> list[dict]:

    settings = config["customers"]
    generation = config["generation"]

    rng = random.Random(seed)

    fake = Faker(generation["locale"])
    fake.seed_instance(seed)

    reference_time = datetime.fromisoformat(
        generation["reference_timestamp"]
    ).astimezone(UTC)

    statuses = settings["statuses"]

    customers = []

    for customer_number in range(start_id, start_id + count):
        customer_id = (
            f"{settings['id_prefix']}{customer_number:0{settings['id_padding']}d}"
        )

        registration_date = reference_time.date() - timedelta(
            days=rng.randint(
                1,
                settings["registration_history_days"],
            )
        )

        customer = {
            "customer_id": customer_id,
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": f"{customer_id.lower()}@example.com",
            "phone": fake.phone_number(),
            "city": fake.city(),
            "state": fake.state(),
            "country": "India",
            "registration_date": registration_date.isoformat(),
            "customer_status": rng.choices(
                list(statuses),
                weights=list(statuses.values()),
                k=1,
            )[0],
            "updated_at": reference_time.isoformat(),
        }

        customers.append(customer)

    return customers

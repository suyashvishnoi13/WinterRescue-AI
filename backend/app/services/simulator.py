import random
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models import (
    EmergencyRequest,
    Shelter,
    Volunteer,
    Inventory,
    Allocation
)


LOCATIONS = [
    ("Kalyanpur", 26.4960, 80.2680),
    ("Swaroop Nagar", 26.4780, 80.3140),
    ("Govind Nagar", 26.4350, 80.3020),
    ("Kidwai Nagar", 26.4250, 80.3310),
    ("Civil Lines", 26.4720, 80.3500),
    ("Barra", 26.4070, 80.2910),
    ("Jajmau", 26.4410, 80.4050),
    ("Nawabganj", 26.4930, 80.3070),
    ("Panki", 26.4680, 80.2440),
    ("Shyam Nagar", 26.4140, 80.3730)
]


def random_location(rng):
    area, lat, lon = rng.choice(LOCATIONS)

    return (
        area,
        round(lat + rng.uniform(-0.008, 0.008), 6),
        round(lon + rng.uniform(-0.008, 0.008), 6)
    )


def generate_simulation(
    db: Session,
    request_count: int = 500,
    shelter_count: int = 20,
    volunteer_count: int = 50,
    seed: int = 42
):
    rng = random.Random(seed)

    try:
        # Reset existing simulation data.
        # Delete dependent records first.

        db.query(Allocation).delete()
        db.query(Inventory).delete()
        db.query(EmergencyRequest).delete()
        db.query(Volunteer).delete()
        db.query(Shelter).delete()

        # Generate shelters and inventory

        total_capacity = 0
        total_inventory = 0

        for i in range(shelter_count):
            area, lat, lon = random_location(rng)

            capacity = rng.randint(15, 40)

            shelter = Shelter(
                name=f"Simulated {area} Shelter {i+1}",
                ngo_name=f"Demo Relief NGO {(i % 5)+1}",
                latitude=lat,
                longitude=lon,
                total_capacity=capacity,
                available_capacity=capacity,
                is_active=True
            )

            db.add(shelter)
            db.flush()

            total_capacity += capacity

            for resource in ["blanket", "food", "medical"]:
                quantity = rng.randint(10, 50)

                db.add(
                    Inventory(
                        shelter_id=shelter.id,
                        resource_type=resource,
                        quantity=quantity
                    )
                )

                total_inventory += quantity

        # Generate volunteers

        vehicle_capacity = {
            "walking": 5,
            "bike": 10,
            "car": 25,
            "van": 50
        }

        for i in range(volunteer_count):
            _, lat, lon = random_location(rng)

            vehicle = rng.choices(
                ["walking", "bike", "car", "van"],
                weights=[10, 45, 30, 15],
                k=1
            )[0]

            db.add(
                Volunteer(
                    name=f"Simulated Volunteer {i+1:03d}",
                    phone=f"{i+1:010d}",
                    latitude=lat,
                    longitude=lon,
                    vehicle_type=vehicle,
                    carrying_capacity=vehicle_capacity[vehicle],
                    is_available=True
                )
            )

        # Generate emergency requests

        severity_distribution = {
            level: 0 for level in range(1, 6)
        }

        resource_distribution = {
            resource: 0
            for resource in [
                "shelter", "blanket", "food", "medical"
            ]
        }

        total_people = 0

        # Fixed timestamp for reproducible benchmarks
        base_time = datetime(
            2026, 12, 17, 12, 0,
            tzinfo=timezone.utc
        )

        for i in range(request_count):
            _, lat, lon = random_location(rng)

            severity = rng.choices(
                [1, 2, 3, 4, 5],
                weights=[10, 15, 30, 30, 15],
                k=1
            )[0]

            resource = rng.choices(
                ["shelter", "blanket", "food", "medical"],
                weights=[40, 30, 20, 10],
                k=1
            )[0]

            people = rng.randint(1, 6)

            medical = (
                resource == "medical"
                or rng.random() < 0.08
            )

            request = EmergencyRequest(
                name=f"Simulated Citizen {i+1:03d}",
                phone=f"{i+1000:010d}",
                latitude=lat,
                longitude=lon,
                people_count=people,
                severity=severity,
                has_children=rng.random() < 0.35,
                has_elderly=rng.random() < 0.30,
                medical_emergency=medical,
                resource_type=resource,
                priority_score=0,
                status="pending",
                is_simulated=True,
                created_at=base_time + timedelta(
                    seconds=rng.randint(0, 21600)
                )
            )

            db.add(request)

            total_people += people
            severity_distribution[severity] += 1
            resource_distribution[resource] += 1

        db.commit()

        return {
            "status": "success",
            "mode": "simulation",
            "seed": seed,
            "requests": request_count,
            "shelters": shelter_count,
            "volunteers": volunteer_count,
            "inventory_records": shelter_count * 3,
            "total_people": total_people,
            "total_shelter_capacity": total_capacity,
            "total_inventory_units": total_inventory,
            "severity_distribution": severity_distribution,
            "resource_distribution": resource_distribution
        }

    except Exception:
        db.rollback()
        raise
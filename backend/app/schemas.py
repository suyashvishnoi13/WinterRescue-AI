from typing import Literal

from pydantic import BaseModel, Field


class RequestCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=10, max_length=20)

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    people_count: int = Field(default=1, ge=1, le=100)
    severity: int = Field(ge=1, le=5)

    has_children: bool = False
    has_elderly: bool = False
    medical_emergency: bool = False

    resource_type: Literal[
        "shelter", "blanket", "food", "medical"
    ]

    is_simulated: Literal[True] = True


class ShelterCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    ngo_name: str = Field(min_length=2, max_length=100)

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    total_capacity: int = Field(gt=0)


class VolunteerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=10, max_length=20)

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    vehicle_type: Literal[
        "bike", "car", "van", "walking"
    ] = "bike"

    carrying_capacity: int = Field(default=10, gt=0)
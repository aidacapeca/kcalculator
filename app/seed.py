"""Load data/foods.json into the database. Foods already there (by id) are left as they are."""

import json
from pathlib import Path

import schemas
from db import SessionLocal
from models.foods import Food

FOODS_FILE = Path(__file__).parent / "data" / "foods.json"


def seed() -> int:
    items = [schemas.FoodResponse(**item) for item in json.loads(FOODS_FILE.read_text(encoding="utf-8"))]
    with SessionLocal() as db:
        existing = {food_id for (food_id,) in db.query(Food.id)}
        new = [Food(**item.model_dump()) for item in items if item.id not in existing]
        db.add_all(new)
        db.commit()
    return len(new)


if __name__ == "__main__":
    print(f"{seed()} foods added")

import logging
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

import schemas
from db import get_db
from models import foods, users
from security import hash_password, require_admin

logger = logging.getLogger(__name__)

# The tables are created by the migrations: alembic upgrade head
app = FastAPI(title="KCalories Calculator")


def save(db: Session, items: list, conflict: str) -> None:
    try:
        db.add_all(items)
        db.commit()
        for item in items:
            db.refresh(item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail=conflict)
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error")
        raise HTTPException(status_code=500, detail="Database error")


@app.get("/")
def root():
    return {"status": "running"}


@app.post("/user", response_model=schemas.UserResponse, tags=["Users"])
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = users.User(
        name=user.name,
        username=user.username,
        password_hash=hash_password(user.password),
        sex=user.sex,
    )
    save(db, [db_user], "Username already taken")
    return db_user


@app.get("/all-users", response_model=list[schemas.UserResponse], tags=["Users"], dependencies=[Depends(require_admin)])
def get_all_users(db: Session = Depends(get_db)):
    return db.query(users.User).all()


@app.get("/user/{user_id}", response_model=schemas.UserResponse, tags=["Users"], dependencies=[Depends(require_admin)])
def get_user_by_id(user_id: UUID, db: Session = Depends(get_db)):
    user = db.query(users.User).filter(users.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.post("/bulk-upload-foods", response_model=list[schemas.FoodResponse], tags=["Foods"], dependencies=[Depends(require_admin)])
def bulk_create_food(food: list[schemas.Food], db: Session = Depends(get_db)):
    if not food:
        raise HTTPException(status_code=400, detail="The food list cannot be empty")
    db_foods = [foods.Food(**item.model_dump()) for item in food]
    save(db, db_foods, "Duplicate or invalid data")
    return db_foods


@app.post("/food", response_model=schemas.FoodResponse, tags=["Foods"], dependencies=[Depends(require_admin)])
def create_food(food: schemas.Food, db: Session = Depends(get_db)):
    db_food = foods.Food(**food.model_dump())
    save(db, [db_food], "Duplicate or invalid data")
    return db_food


@app.get("/all-foods", response_model=list[schemas.FoodResponse], tags=["Foods"])
def get_all_foods(db: Session = Depends(get_db)):
    return db.query(foods.Food).order_by(foods.Food.name).all()


@app.get("/food/{food_id}", response_model=schemas.FoodResponse, tags=["Foods"])
def get_food_by_id(food_id: UUID, db: Session = Depends(get_db)):
    food = db.query(foods.Food).filter(foods.Food.id == food_id).first()
    if not food:
        raise HTTPException(status_code=404, detail="Food not found")
    return food

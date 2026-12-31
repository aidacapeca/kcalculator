from pydantic import BaseModel, Field
from typing import Optional
import uuid 

class Food(BaseModel):
    name: str 
    calories_per_unit: float 
    proteins_per_unit: float
    serving_unit: str
    serving_size: Optional[float] = None
    category: Optional[str] = None
    image_url: Optional[str] = None

class FoodUpdate(BaseModel):
    name: Optional[str] = None
    calories_per_unit: Optional[float] = None
    proteins_per_unit: Optional[float] = None
    serving_unit: Optional[str] = None
    serving_size: Optional[float] = None
    category: Optional[str] = None
    image_url: Optional[str] = None

class FoodBulkUpdate(FoodUpdate):
    id: uuid.UUID

class FoodResponse(Food):
    id: uuid.UUID 
    
    class Config: 
        from_attributes = True  # convert SQLAlchemy to JSON



class UserCreate(BaseModel):
    name: str
    username: str 
    password: str = Field(min_length=8, max_length=128)
    sex: Optional[str] = None 
    
class UserResponse(BaseModel):
    id: uuid.UUID
    name: str
    username: str 
    sex: Optional[str] = None
    
    class Config: 
        from_attributes = True

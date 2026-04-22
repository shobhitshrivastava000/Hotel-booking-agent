from pydantic import BaseModel
from typing import Optional, List

class ChatRequest(BaseModel):
    message: str
    user_id: Optional[str] = None 
    history: Optional[List[dict]] = []

class UserSignup(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class BookingRequest(BaseModel):
    hotel_id: str
    hotel_name: str
    user_id: str
    check_in: str
    check_out: str
    total_price: float

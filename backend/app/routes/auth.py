from fastapi import APIRouter, HTTPException
from app.models.schemas import UserSignup, UserLogin
from app.utils.auth import hash_password, verify_password
import motor.motor_asyncio
from app.config import MONGO_URL

router = APIRouter(prefix="/api/auth", tags=["auth"])

# MongoDB connection
try:
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=5000)
    db = client.ai_hotel_booking
    use_mongodb = True
except Exception as e:
    use_mongodb = False
    print(f"MongoDB setup error: {e}")

@router.post("/signup")
async def signup(user: UserSignup):
    if use_mongodb:
        existing_user = await db.users.find_one({"username": user.username})
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already registered")
        
        hashed_password = hash_password(user.password)
        new_user = {
            "username": user.username, 
            "email": user.email,
            "password": hashed_password
        }
        result = await db.users.insert_one(new_user)
        return {"status": "success", "user_id": str(result.inserted_id)}
    return {"status": "error", "message": "MongoDB required for auth"}

@router.post("/login")
async def login(user: UserLogin):
    if use_mongodb:
        db_user = await db.users.find_one({"username": user.username})
        if db_user:
            if verify_password(user.password, db_user["password"]):
                return {"status": "success", "user_id": str(db_user["_id"]), "username": db_user["username"]}
        
        raise HTTPException(status_code=400, detail="Invalid username or password")
    return {"status": "error", "message": "MongoDB required for auth"}

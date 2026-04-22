from fastapi import APIRouter, HTTPException
from app.models.schemas import BookingRequest
from app.utils.email import send_confirmation_email
import motor.motor_asyncio
import stripe
import os
import json
from app.config import MONGO_URL, STRIPE_SECRET_KEY, FRONTEND_URL

router = APIRouter(prefix="/api/bookings", tags=["bookings"])

# MongoDB connection
try:
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=5000)
    db = client.ai_hotel_booking
    use_mongodb = True
except Exception as e:
    use_mongodb = False
    print(f"MongoDB setup error: {e}")

# Initialize Stripe
stripe.api_key = STRIPE_SECRET_KEY

@router.post("/")
async def book_hotel(request: BookingRequest):
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'inr',
                    'product_data': {
                        'name': request.hotel_name,
                        'description': f"Stay from {request.check_in} to {request.check_out}",
                    },
                    'unit_amount': int(request.total_price * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=f'{FRONTEND_URL}/?payment=success',
            cancel_url=f'{FRONTEND_URL}/?payment=cancel',
        )

        booking = {
            "hotel_id": request.hotel_id,
            "hotel_name": request.hotel_name,
            "user_id": request.user_id,
            "check_in": request.check_in,
            "check_out": request.check_out,
            "total_price": request.total_price,
            "status": "pending_payment",
            "stripe_session_id": checkout_session.id,
            "timestamp": str(os.urandom(4).hex())
        }
        
        if use_mongodb:
            await db.bookings.insert_one(booking)
            
        return {"status": "success", "checkout_url": checkout_session.url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{user_id}")
async def get_bookings(user_id: str):
    if use_mongodb:
        try:
            bookings = await db.bookings.find({"user_id": user_id}).to_list(100)
            for b in bookings:
                b["_id"] = str(b["_id"])
            return bookings
        except Exception as e:
            print(f"MongoDB Fetch Error: {e}")
    
    # JSON Fallback
    bookings_file = "app/data/bookings.json"
    if os.path.exists(bookings_file):
        with open(bookings_file, "r") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

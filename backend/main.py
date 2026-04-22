from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from agent import HotelAgent
import motor.motor_asyncio
import stripe
import hashlib
import bcrypt
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from jose import JWTError, jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os


load_dotenv()

# Security settings
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-for-jwt-change-this")
ALGORITHM = "HS256"

# Stripe Configuration
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "") # Test key

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB connection with fallback
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
use_mongodb = True
try:
    client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=5000)
    db = client.ai_hotel_booking 
except Exception as e:
    use_mongodb = False
    print(f"MongoDB setup error: {e}")

agent = HotelAgent()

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
    user_id: str # Now we use user_id instead of user_name
    check_in: str
    check_out: str
    total_price: float

@app.get("/")
async def root():
    return {"message": "Hotel Booking AI Agent API"}

# Email Helper Function
def send_confirmation_email(user_email, booking_details):
    # Get credentials from .env
    sender_email = os.getenv("SMTP_EMAIL")
    sender_password = os.getenv("SMTP_PASSWORD")
    
    if not sender_email or not sender_password:
        print("Email credentials not set. Skipping email.")
        return

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = user_email
    msg['Subject'] = f"BOOKING INVOICE: {booking_details['hotel_name']}"

    body = f"""
    ================================================
               STAYSMART AI - INVOICE
    ================================================
    Booking ID: {booking_details.get('timestamp', 'N/A').upper()}
    Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}
    
    CUSTOMER DETAILS:
    Email: {user_email}
    
    RESERVATION SUMMARY:
    Hotel: {booking_details['hotel_name']}
    Check-in: {booking_details['check_in']}
    Check-out: {booking_details['check_out']}
    
    CHARGES:
    Accommodation Total: ₹{booking_details['total_price']}
    Taxes & Fees: Inclusive
    ------------------------------------------------
    TOTAL AMOUNT DUE: ₹{booking_details['total_price']}
    ------------------------------------------------
    STATUS: PAID / CONFIRMED
    
    Thank you for using StaySmart AI - Your autonomous travel partner.
    ================================================
    """
    msg.attach(MIMEText(body, 'plain'))

    try:
        # Using Port 465 (SSL) which is more stable for Gmail
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        print("Confirmation email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")

# Auth Endpoints
@app.post("/signup")
async def signup(user: UserSignup):
    if use_mongodb:
        # Check if user exists
        existing_user = await db.users.find_one({"username": user.username})
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already registered")
        
        hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
        new_user = {
            "username": user.username, 
            "email": user.email,
            "password": hashed_password.decode('utf-8')
        }
        result = await db.users.insert_one(new_user)
        return {"status": "success", "user_id": str(result.inserted_id)}
    return {"status": "error", "message": "MongoDB required for auth"}

@app.post("/login")
async def login(user: UserLogin):
    if use_mongodb:
        db_user = await db.users.find_one({"username": user.username})
        if db_user:
            # Verify hashed password
            password_bytes = user.password.encode('utf-8')
            hashed_bytes = db_user["password"].encode('utf-8')
            if bcrypt.checkpw(password_bytes, hashed_bytes):
                return {"status": "success", "user_id": str(db_user["_id"]), "username": db_user["username"]}
        
        raise HTTPException(status_code=400, detail="Invalid username or password")
    return {"status": "error", "message": "MongoDB required for auth"}

@app.post("/chat")
async def chat(request: ChatRequest):
    intent_data = await agent.parse_intent(request.message, request.history)
    
    # Logic to handle search/recommend
    results = []
    recommendations = []
    auto_booking_msg = ""
    
    if intent_data["intent"] == "search" or intent_data.get("autonomous_booking"):
        if intent_data.get("real_hotels"):
            results = intent_data["real_hotels"]
            for i, hotel in enumerate(results):
                hotel["id"] = hotel.get("id", f"real-{i}")
        
        recommendations = agent.get_recommendations(results, intent_data.get("budget"))

        # AUTONOMOUS BOOKING LOGIC
        if intent_data.get("autonomous_booking") and request.user_id and results:
            best_hotel = sorted(results, key=lambda x: x['rating'], reverse=True)[0]
            
            # Create Stripe Session for Autonomous Booking
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'inr',
                        'product_data': {'name': best_hotel["name"]},
                        'unit_amount': int(best_hotel["price"] * 100),
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url='http://localhost:5173/?payment=success',
                cancel_url='http://localhost:5173/?payment=cancel',
            )

            booking = {
                "hotel_id": best_hotel.get("id", "auto-0"),
                "hotel_name": best_hotel["name"],
                "user_id": request.user_id,
                "check_in": intent_data.get("check_in", "2026-05-10"),
                "check_out": intent_data.get("check_out", "2026-05-12"),
                "total_price": best_hotel["price"],
                "status": "pending_payment",
                "stripe_session_id": checkout_session.id,
                "timestamp": str(os.urandom(4).hex())
            }
            
            if use_mongodb:
                await db.bookings.insert_one(booking)
                auto_booking_msg = f" ✅ AUTONOMOUS ACTION: I've prepared your booking for **{best_hotel['name']}**. Please [CLICK HERE TO COMPLETE PAYMENT]({checkout_session.url})"

    # Use follow-up question if AI provided one
    if intent_data.get("follow_up_question"):
        reply = intent_data["follow_up_question"]
    else:
        reply = f"I found {len(results)} hotel options. {auto_booking_msg}" if results else "I couldn't find any results for your criteria."
    
    return {
        "intent": intent_data,
        "results": results,
        "recommendations": recommendations,
        "reply": reply
    }

@app.post("/book")
async def book_hotel(request: BookingRequest):
    try:
        # Create Stripe Checkout Session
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
            success_url='http://localhost:5173/?payment=success',
            cancel_url='http://localhost:5173/?payment=cancel',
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
@app.get("/bookings/{user_id}")
async def get_bookings(user_id: str):
    if use_mongodb:
        try:
            # Filter by user_id
            bookings = await db.bookings.find({"user_id": user_id}).to_list(100)
            for b in bookings:
                b["_id"] = str(b["_id"])
            return bookings
        except Exception as e:
            print(f"MongoDB Fetch Error: {e}")
    
    # JSON Fallback
    import json
    bookings_file = "bookings.json"
    if os.path.exists(bookings_file):
        with open(bookings_file, "r") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

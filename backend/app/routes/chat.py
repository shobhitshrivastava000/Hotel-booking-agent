from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest
from app.agent.agent import HotelAgent
import motor.motor_asyncio
import stripe
import os
from app.config import MONGO_URL, STRIPE_SECRET_KEY, FRONTEND_URL

router = APIRouter(prefix="/api/chat", tags=["chat"])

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
agent = HotelAgent()

@router.post("/")
async def chat(request: ChatRequest):
    intent_data = await agent.parse_intent(request.message, request.history)
    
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
                success_url=f'{FRONTEND_URL}/?payment=success',
                cancel_url=f'{FRONTEND_URL}/?payment=cancel',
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

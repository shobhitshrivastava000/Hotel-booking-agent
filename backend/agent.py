import os
import json
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class HotelAgent:
    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("XAI_API_KEY"), 
            base_url="https://api.groq.com/openai/v1",
        )
        self.model_name = "llama-3.3-70b-versatile"
        self.system_prompt = """
        You are a smart hotel booking agent. Your job is to extract user intent and provide hotel recommendations.
        
        Required Slots:
        1. location
        2. budget (in ₹)
        3. dates (check_in and check_out in YYYY-MM-DD format)

        Since you don't have real-time web search access, you should:
        - If all slots are present, provide 3-5 REASONABLE hotel suggestions for the requested location based on your training data.
         Return a JSON object with:
        - intent: "search" or "book"
        - location: str
        - budget: float
        - check_in: str (YYYY-MM-DD)
        - check_out: str (YYYY-MM-DD)
        - selected_hotel_index: int (if the user wants to book a specific one from the previous list, provide the index 0-4, otherwise -1)
        - follow_up_question: str (if info is missing)
        - autonomous_booking: bool (true if the user explicitly said "book the best one" or "reserve it")
        
        {
            "location": string | null,
            "check_in": string | null,
            "check_out": string | null,
            "budget": number | null,
            "intent": "search" | "chat" | "book",
            "selected_hotel_index": number,
            "follow_up_question": string | null,
            "autonomous_booking": boolean,
            "real_hotels": [
                {
                    "name": string,
                    "price": number,
                    "rating": number,
                    "description": string,
                    "image_url": string (relevant unsplash image URL),
                    "location": string
                }
            ] | null
        }
        
        Assume current year is 2026. Return ONLY JSON.
        """

    async def parse_intent(self, user_query: str, history: list = []):
        try:
            messages = [{"role": "system", "content": self.system_prompt}]
            for h in history[-5:]:
                role = "assistant" if h["role"] == "assistant" else "user"
                messages.append({"role": role, "content": h["text"]})
            
            messages.append({"role": "user", "content": user_query})

            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                response_format={"type": "json_object"}
            )

            text = response.choices[0].message.content.strip()
            return json.loads(text)
            
        except Exception as e:
            print(f"Error with Groq API: {e}")
            return {
                "location": None,
                "check_in": None,
                "check_out": None,
                "budget": None,
                "intent": "chat",
                "follow_up_question": f"I'm having trouble connecting to the AI. Error: {str(e)[:50]}...",
                "real_hotels": None
            }

    def get_recommendations(self, hotels, budget=None):
        if not hotels:
            return []
        
        try:
            cheapest = min(hotels, key=lambda x: x.get('price', 999999))
            best_value = max(hotels, key=lambda x: x.get('rating', 0))
            luxury = max(hotels, key=lambda x: x.get('price', 0))

            recommendations = [
                {"type": "Cheapest", "hotel": cheapest},
                {"type": "Best Value", "hotel": best_value},
                {"type": "Luxury Option", "hotel": luxury}
            ]
            
            unique_recs = []
            seen_ids = set()
            for rec in recommendations:
                h_id = rec['hotel'].get('id') or rec['hotel'].get('name')
                if h_id not in seen_ids:
                    unique_recs.append(rec)
                    seen_ids.add(h_id)
            
            return unique_recs
        except:
            return []

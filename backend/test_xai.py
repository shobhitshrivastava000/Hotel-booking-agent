import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("XAI_API_KEY"),
    base_url="https://api.x.ai/v1",
)

try:
    response = client.chat.completions.create(
        model="grok-2",
        messages=[{"role": "user", "content": "Search for hotels in Ahmedabad and return a JSON list of 3 hotels."}]
    )
    print("Success!")
    print(response.choices[0].message.content)
except Exception as e:
    print(f"Error: {e}")

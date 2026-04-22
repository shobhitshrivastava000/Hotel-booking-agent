from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, chat, bookings

# Create FastAPI app
app = FastAPI(
    title="Hotel Booking AI Agent API",
    description="AI-powered hotel booking system",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(bookings.router)

@app.get("/")
async def root():
    return {"message": "Hotel Booking AI Agent API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "ok"}

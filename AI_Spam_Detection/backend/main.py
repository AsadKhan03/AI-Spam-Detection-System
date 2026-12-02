
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
from pathlib import Path

# Create FastAPI application
app = FastAPI(
    title="AI Spam Detection API",
    description="API for detecting spam messages",
    version="1.0"
)

# Load trained AI model
MODEL_PATH = (
    Path(__file__).resolve().parent.parent
    / "model"
    / "spam_detector.pkl"
)

model = joblib.load(MODEL_PATH)


# Input data structure
class MessageRequest(BaseModel):
    message: str


# Home route
@app.get("/")
def home():
    return {
        "message": "AI Spam Detection API is running",
        "status": "Success"
    }


# Spam prediction route
@app.post("/predict")
def predict_spam(data: MessageRequest):

    message = data.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    # Make prediction
    prediction = int(model.predict([message])[0])

    # Get prediction confidence
    probabilities = model.predict_proba([message])[0]

    confidence = float(probabilities[prediction])

    if prediction == 1:
        result = "Spam"
    else:
        result = "Not Spam"

    return {
        "message": message,
        "prediction": result,
        "confidence": round(confidence * 100, 2)
    }

# API health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "message": "AI Spam Detection API is ready"
    }

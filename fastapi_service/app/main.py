from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
# from app.database.models import PredictionHistory
from app.database import initialize_database
from app.routers import health, prediction, review, auth
from app.ml.model_loader import load_ml_artifacts
# from app.routers.prediction import predict_review

#load mf model and artifacts at the starting of app startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    app.state.ml_artifacts=load_ml_artifacts()
    yield

app=FastAPI(title="Medicine Review AI service",lifespan=lifespan)

#CORS 

# CORS configuration for React frontend

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)




app.include_router(health.router,tags=['Health'])
app.include_router(prediction.router,tags=["Prediction"])
app.include_router(review.router,tags=["Review"])
app.include_router(auth.router)
@app.get("/")
def home():
    return {
        "message":"Welcome to medicine Review"
    }



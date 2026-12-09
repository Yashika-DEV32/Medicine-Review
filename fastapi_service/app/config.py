import os
from dotenv import load_dotenv
# Load environment variables from .env
load_dotenv()

class Settings:

    APP_NAME = os.getenv(
        "APP_NAME",
        "MediReview AI Service"
    )

    APP_VERSION = os.getenv(
        "APP_VERSION",
        "1.0.0"
    )

    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    DB_HOST = os.getenv("DB_HOST")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_NAME = os.getenv("DB_NAME")

    MODEL_PATH = os.getenv(
        "MODEL_PATH",
        "app/ml/artifacts/best_model.joblib"
    )

    VECTORIZER_PATH = os.getenv(
        "VECTORIZER_PATH",
        "app/ml/artifacts/tfidf.joblib"
    )

    LABEL_MAPPING_PATH = os.getenv(
        "LABEL_MAPPING_PATH",
        "app/ml/artifacts/label_mapping.json"
    )


settings = Settings()
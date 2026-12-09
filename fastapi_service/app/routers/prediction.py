from fastapi import APIRouter,HTTPException, Request, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.schemas.review import (ReviewInput,PredictionResponse)
from app.ml.predict import predict_review
from app.database.crud import save_prediction

#to predict result through ml model
router=APIRouter()
@router.post("/predict",response_model=PredictionResponse)
def create_prediction(
    data:ReviewInput,
    request:Request,
    db:Session=Depends(get_db)
):
    try:
        artifacts=request.app.state.ml_artifacts
        #generate prediction
        prediction,cleaned_review=predict_review(data.review,artifacts)

        #save prediction
        review_id=save_prediction(
            db=db,
            disease=data.disease,
            medicine=data.medicine,
            review=data.review,
            cleaned_review=cleaned_review,
            prediction=prediction

        )
           
            

        return{
            "review_id":review_id,
            "disease":data.disease,
            "medicine":data.medicine,
            "cleaned_review":cleaned_review,
            "prediction":prediction,
            "status":"success"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"prediction failed{str(e)}"
        )
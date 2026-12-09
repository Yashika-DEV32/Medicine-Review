from fastapi import APIRouter,Request

router=APIRouter()
@router.get("/health")
def health_check(request: Request):

    model_loaded = (
        getattr(request.app.state, "ml_artifacts", None)
        is not None
    )

    return {
        "status": "healthy",
        "service": "MediReview AI Service",
        "model_loaded": model_loaded
    }
#route apis to fastapi for crud operations
from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    Depends,
    UploadFile,
    File
)

from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.database.crud import (
    save_prediction,
    get_all_review,
    get_review_by_id,
    get_review_entities,
    update_review_by_id,
    delete_review_by_id,
    patch_review_by_id,
    save_human_assessment
)

from app.schemas.review import (
    ReviewInput,
    PredictionResponse,
    UpdateReview,
    UpdatePatchReview,
    HumanAssessmentInput
)

from app.ml.predict import predict_review

from app.auth import get_current_user

from app.utils.pdf_reader import extract_text_from_pdf


router = APIRouter()



# PDF UPLOAD SIZE
MAX_PDF_SIZE = 5 * 1024 * 1024  # 5 MB


# 
# CREATE REVIEW + ML PREDICTION + NER

@router.post("/")
def add_review(
    data: ReviewInput,
    request: Request,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    artifacts = request.app.state.ml_artifacts

    prediction, cleaned_review = predict_review(
        data.review,
        artifacts
    )

    review_id = save_prediction(
        db=db,
        user_id=current_user["id"],
        disease=data.disease,
        medicine=data.medicine,
        review=data.review,
        cleaned_review=cleaned_review,
        prediction=prediction
    )

    entities = get_review_entities(
        db=db,
        review_id=review_id
    )

    return {
        "message": "Review, prediction and entities saved successfully",
        "review_id": review_id,
        "user_id": current_user["id"],
        "review": data.review,
        "cleaned_review": cleaned_review,
        "prediction": prediction,
        "entities": [
            {
                "text": entity.entity_text,
                "label": entity.entity_label,
                "context": entity.context,
                "start": entity.start,
                "end": entity.end
            }
            for entity in entities
        ]
    }



# GET ALL REVIEWS + HUMAN ASSESSMENT

@router.get("/reviews")
def all_reviews(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    reviews = get_all_review(
        db=db,
        user_id=current_user["id"]
    )

    return [
        {
            "id": review.id,
            "user_id": review.user_id,
            "disease": review.disease,
            "medicine": review.medicine,
            "review": review.review,
            "cleaned_review": review.cleaned_review,
            "prediction": review.prediction,
            "created_at": review.created_at,

            # Human safety reviewer assessment
            "human_assessment": review.human_assessment,
            "assessment_notes": review.assessment_notes,
            "assessed_by": review.assessed_by,
            "assessed_by_name": review.assessed_by_name,
            "assessed_at": review.assessed_at
        }
        for review in reviews
    ]



# GET REVIEW BY ID + EXTRACTED ENTITIES
# + HUMAN ASSESSMENT


@router.get("/reviews/{review_id}")
def review_id(
    review_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    review = get_review_by_id(
        db=db,
        review_id=review_id,
        user_id=current_user["id"]
    )

    if review is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    entities = get_review_entities(
        db=db,
        review_id=review_id
    )

    return {
        # Basic review information
        "id": review.id,
        "user_id": review.user_id,
        "disease": review.disease,
        "medicine": review.medicine,
        "review": review.review,
        "cleaned_review": review.cleaned_review,
        "prediction": review.prediction,
        "created_at": review.created_at,

        # Human safety reviewer assessment
        "human_assessment": review.human_assessment,
        "assessment_notes": review.assessment_notes,
        "assessed_by": review.assessed_by,
        "assessed_by_name": review.assessed_by_name,
        "assessed_at": review.assessed_at,

        # Extracted medical entities
        "entities": [
            {
                "id": entity.id,
                "text": entity.entity_text,
                "label": entity.entity_label,
                "context": entity.context,
                "start": entity.start,
                "end": entity.end
            }
            for entity in entities
        ]
    }


# UPDATE REVIEW
@router.put("/reviews/{review_id}")
def update_review(
    review_id: int,
    data: UpdateReview,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    review = update_review_by_id(
        db=db,
        review_id=review_id,
        user_id=current_user["id"],
        data=data
    )

    if review is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    return {
        "message": "Review updated successfully",
        "review_id": review_id
    }



# PARTIAL UPDATE - POST
@router.post("/reviews/{review_id}/partial-update")
def partial_update_post(
    review_id: int,
    data: UpdatePatchReview,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    review = patch_review_by_id(
        db=db,
        review_id=review_id,
        user_id=current_user["id"],
        data=data
    )

    if review is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    return {
        "message": "Review partially updated successfully",
        "review_id": review_id
    }


# PATCH REVIEW


@router.patch("/reviews/{review_id}")
def patch_review(
    review_id: int,
    data: UpdatePatchReview,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    review = patch_review_by_id(
        db=db,
        review_id=review_id,
        user_id=current_user["id"],
        data=data
    )

    if review is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    return {
        "message": "Review updated successfully",
        "review_id": review_id
    }



# DELETE REVIEW
@router.delete("/reviews/{review_id}")
def delete_review(
    review_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    delete_id = delete_review_by_id(
        db=db,
        review_id=review_id,
        user_id=current_user["id"]
    )

    if delete_id is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    return {
        "message": "Review deleted successfully",
        "review_id": delete_id
    }


#
# DELETE REVIEW - POST
# 

@router.post("/reviews/{review_id}/delete")
def delete_review_post(
    review_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    delete_id = delete_review_by_id(
        db=db,
        review_id=review_id,
        user_id=current_user["id"]
    )

    if delete_id is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    return {
        "message": "Review deleted successfully",
        "review_id": delete_id
    }


# EXTRACT TEXT FROM PDF
@router.post("/extract-pdf")
async def extract_pdf(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user)
):

    filename = (file.filename or "").lower()

    # Check file extension
    if not filename.endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    # Read one byte over the limit to detect oversized files
    pdf_bytes = await file.read(MAX_PDF_SIZE + 1)

    if not pdf_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    # Check file size
    if len(pdf_bytes) > MAX_PDF_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF is too large. Maximum allowed size is 5 MB."
        )

    # Verify PDF signature
    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid PDF."
        )

    # Extract text from PDF
    try:
        extracted_text = extract_text_from_pdf(pdf_bytes)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception:
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not read this PDF. "
                "Please upload a valid, readable PDF."
            )
        )

    extracted_text = (extracted_text or "").strip()

    # Reject only when no text could be extracted
    if not extracted_text:
        raise HTTPException(
            status_code=400,
            detail=(
                "No readable text found in this PDF. "
                "Please upload a text-based PDF; "
                "scanned PDFs are not supported."
            )
        )

    return {
        "message": "PDF text extracted successfully",
        "filename": file.filename,
        "extracted_text": extracted_text
    }

# HUMAN SAFETY REVIEWER ASSESSMENT
@router.post("/reviews/{review_id}/assessment")
def submit_human_assessment(
    review_id: int,
    data: HumanAssessmentInput,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    allowed_assessments = [
        "side_effect_confirmed",
        "no_side_effect_identified",
        "requires_further_review"
    ]

    if data.human_assessment not in allowed_assessments:
        raise HTTPException(
            status_code=400,
            detail="Invalid human assessment"
        )

    review = save_human_assessment(
        db=db,
        review_id=review_id,
        user_id=current_user["id"],
        username=current_user["username"],
        human_assessment=data.human_assessment,
        assessment_notes=data.assessment_notes
    )

    if review is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    return {
        "message": "Human assessment saved successfully",
        "review_id": review.id,
        "human_assessment": review.human_assessment,
        "assessment_notes": review.assessment_notes,
        "assessed_by": review.assessed_by,
        "assessed_by_name": review.assessed_by_name,
        "assessed_at": review.assessed_at
    }

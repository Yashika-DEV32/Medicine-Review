
from sqlalchemy.orm import Session

from app.database.models import PredictionHistory, ExtractedEntity
from app.utils.entity_extractor import extract_medical_entities
from app.ml.predict import predict_review
from app.ml.model_loader import load_ml_artifacts
from datetime import datetime, timezone

# --------------------------------
# HELPER: SAVE EXTRACTED ENTITIES
# --------------------------------

def save_review_entities(
    db: Session,
    review_id: int,
    review_text: str
):
    extracted_entities = extract_medical_entities(review_text)

    for entity in extracted_entities:
        new_entity = ExtractedEntity(
            review_id=review_id,
            entity_text=entity["text"],
            entity_label=entity["label"],
            context=entity["context"],
            start=entity["start"],
            end=entity["end"]
        )

        db.add(new_entity)


# UPDATE EXTRACTED ENTITIES


def refresh_review_entities(
    db: Session,
    review_id: int,
    review_text: str
):
    # Remove previously extracted entities
    db.query(ExtractedEntity).filter(
        ExtractedEntity.review_id == review_id
    ).delete(synchronize_session=False)

    # Extract and save entities from updated review
    save_review_entities(
        db=db,
        review_id=review_id,
        review_text=review_text
    )


# --------------------------------
# CREATE REVIEW
# --------------------------------

def create_review(
    db: Session,
    user_id: int,
    data,
    cleaned_review,
    prediction
):
    return save_prediction(
        db=db,
        user_id=user_id,
        disease=data.disease,
        medicine=data.medicine,
        review=data.review,
        cleaned_review=cleaned_review,
        prediction=prediction
    )


# --------------------------------
# GET ALL REVIEWS
# --------------------------------

def get_all_review(db: Session, user_id: int):

    return db.query(PredictionHistory).filter(
        PredictionHistory.user_id == user_id
    ).order_by(
        PredictionHistory.created_at.desc()
    ).all()


# --------------------------------
# GET REVIEW BY ID
# --------------------------------

def get_review_by_id(
    db: Session,
    review_id: int,
    user_id: int
):
    return db.query(PredictionHistory).filter(
        PredictionHistory.id == review_id,
        PredictionHistory.user_id == user_id
    ).first()


# --------------------------------
# GET EXTRACTED ENTITIES
# --------------------------------

def get_review_entities(
    db: Session,
    review_id: int
):
    return db.query(ExtractedEntity).filter(
        ExtractedEntity.review_id == review_id
    ).order_by(
        ExtractedEntity.start.asc()
    ).all()



# UPDATE REVIEW
def update_review_by_id(
    db: Session,
    review_id: int,
    user_id: int,
    data
):
    review = get_review_by_id(
        db=db,
        review_id=review_id,
        user_id=user_id
    )

    if review is None:
        return None

    try:
        review.disease = data.disease
        review.medicine = data.medicine
        review.review = data.review

        artifacts = load_ml_artifacts()

        prediction, cleaned_review = predict_review(
            data.review,
            artifacts
        )

        review.cleaned_review = cleaned_review
        review.prediction = prediction

        # Re-extract entities from updated review
        refresh_review_entities(
            db=db,
            review_id=review_id,
            review_text=data.review
        )

        db.commit()
        db.refresh(review)

        return review

    except Exception:
        db.rollback()
        raise


# --------------------------------
# PATCH REVIEW
# --------------------------------

def patch_review_by_id(
    db: Session,
    review_id: int,
    user_id: int,
    data
):
    review = get_review_by_id(
        db=db,
        review_id=review_id,
        user_id=user_id
    )

    if review is None:
        return None

    try:
        update_data = data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(review, field, value)

        # Re-run ML and NER only when review text changes
        if "review" in update_data:

            artifacts = load_ml_artifacts()

            prediction, cleaned_review = predict_review(
                review.review,
                artifacts
            )

            review.cleaned_review = cleaned_review
            review.prediction = prediction

            refresh_review_entities(
                db=db,
                review_id=review_id,
                review_text=review.review
            )

        db.commit()
        db.refresh(review)

        return review

    except Exception:
        db.rollback()
        raise


# --------------------------------
# DELETE REVIEW
# --------------------------------

def delete_review_by_id(
    db: Session,
    review_id: int,
    user_id: int
):
    review = get_review_by_id(
        db=db,
        review_id=review_id,
        user_id=user_id
    )

    if review is None:
        return None

    try:
        # Delete associated entities first
        db.query(ExtractedEntity).filter(
            ExtractedEntity.review_id == review_id
        ).delete(synchronize_session=False)

        # Delete the review
        db.delete(review)

        db.commit()

        return review_id

    except Exception:
        db.rollback()
        raise


# --------------------------------
# SAVE PREDICTION + ENTITIES
# --------------------------------

def save_prediction(
    db: Session,
    user_id: int,
    disease,
    medicine,
    review,
    cleaned_review,
    prediction
):
    try:
        # Create main review record
        new_prediction = PredictionHistory(
            user_id=user_id,
            disease=disease,
            medicine=medicine,
            review=review,
            cleaned_review=cleaned_review,
            prediction=prediction
        )

        db.add(new_prediction)

        # Generate review ID
        db.flush()

        # Extract and save medical entities
        save_review_entities(
            db=db,
            review_id=new_prediction.id,
            review_text=review
        )

        # Save review and entities together
        db.commit()

        db.refresh(new_prediction)

        return new_prediction.id

    except Exception:
        db.rollback()
        raise

# --------------------------------
# SAVE HUMAN REVIEWER ASSESSMENT
# --------------------------------
def save_human_assessment(
    db: Session,
    review_id: int,
    user_id: int,
    username: str,
    human_assessment: str,
    assessment_notes: str | None
):
    review = get_review_by_id(
        db=db,
        review_id=review_id,
        user_id=user_id
    )

    if review is None:
        return None

    try:
        review.human_assessment = human_assessment
        review.assessment_notes = assessment_notes

        # Store logged-in analyst details
        review.assessed_by = user_id
        review.assessed_by_name = username

        review.assessed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(review)

        return review

    except Exception:
        db.rollback()
        raise
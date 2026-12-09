
from app.ml.preprocessing import clean_review


def predict_review(review, artifacts):

    model = artifacts["model"]
    vectorizer = artifacts["vectorizer"]
    label_mapping = artifacts["label_mapping"]

    cleaned_review = clean_review(review)

    transformed_text = vectorizer.transform([cleaned_review])

    prediction = model.predict(transformed_text)[0]

    prediction = str(prediction)

    # Support both mapping formats:
    # {"neutral": 0, "no side effect": 1, "side effect": 2}
    # {"0": "neutral", "1": "no side effect", "2": "side effect"}

    if prediction in label_mapping:
        prediction_label = label_mapping[prediction]

    else:
        prediction_label = next(
            (
                label
                for label, class_id in label_mapping.items()
                if str(class_id) == prediction
            ),
            prediction
        )

    return str(prediction_label), cleaned_review

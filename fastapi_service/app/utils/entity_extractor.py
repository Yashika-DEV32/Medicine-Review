
from gliner import GLiNER

from app.utils.symptom_context import detect_symptom_context


# Load the GLiNER model once
model = GLiNER.from_pretrained("urchade/gliner_small-v2.1")


def extract_entities(text: str):
    """
    Extract medicine, disease and symptom entities.
    Separate grouped symptoms into individual entities.
    """

    if not text or not text.strip():
        return []

    labels = [
        "medicine",
        "disease",
        "symptom"
    ]

    entities = model.predict_entities(
        text,
        labels,
        threshold=0.4
    )

    extracted_entities = []

    for entity in entities:

        entity_text = entity["text"]
        label = entity["label"]
        start = entity["start"]

        # Separate grouped symptoms
        if label == "symptom" and " and " in entity_text.lower():

            parts = entity_text.split(" and ")
            current_position = start

            for part in parts:
                part = part.strip()

                part_start = text.find(part, current_position)
                part_end = part_start + len(part)

                extracted_entities.append({
                    "text": part,
                    "label": label,
                    "start": part_start,
                    "end": part_end
                })

                current_position = part_end

        else:
            extracted_entities.append({
                "text": entity_text,
                "label": label,
                "start": entity["start"],
                "end": entity["end"]
            })

    return extracted_entities


def extract_medical_entities(text: str):
    """
    Extract medical entities and add symptom context.
    """

    entities = extract_entities(text)

    for entity in entities:

        if entity["label"] == "symptom":

            entity["context"] = detect_symptom_context(
                text,
                entity
            )

        else:
            entity["context"] = "not_applicable"

    return entities

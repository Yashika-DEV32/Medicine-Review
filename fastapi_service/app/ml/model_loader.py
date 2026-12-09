import joblib
import json
from pathlib import Path
from app.config import settings

#loading existing model path , artifacts and mappings

def load_ml_artifacts():
    model_path=Path(settings.MODEL_PATH)
    vectorizer_path=Path(settings.VECTORIZER_PATH)
    mapping_path=Path(settings.LABEL_MAPPING_PATH)

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model not found {model_path}"
        )

    if not vectorizer_path.exists():
        raise FileNotFoundError(
            f"Vectorizer not found {vectorizer_path}"
        )

    if not mapping_path.exists():
        raise FileNotFoundError(
            f"mapping not found {mapping_path}"
        )

    model=joblib.load(model_path)
    vectorizer=joblib.load(vectorizer_path)
    with open(mapping_path,"r",encoding="utf-8")as f:
        label_mapping=json.load(f)

    return{
        "model":model,
        "vectorizer":vectorizer,
        "label_mapping":label_mapping
    }

    
# mod=load_ml_artifacts()
# print(mod)
import re

from app.database.connection import SessionLocal
from app.database.models import SymptomMaster


class SymptomExtractor:

    def _get_symptom_names(self, symptom):

        names = []

        if symptom.symptom_name:
            names.append(symptom.symptom_name)

        if symptom.aliases:
            aliases = symptom.aliases.split(",")

            names.extend(
                alias.strip()
                for alias in aliases
                if alias.strip()
            )

        return names

    def extract_symptoms(self, review: str):

        db = SessionLocal()

        try:
            symptoms = db.query(SymptomMaster).filter(
                SymptomMaster.is_active == True
            ).all()

            extracted_symptoms = []
            matched_names = set()

            for symptom in symptoms:

                search_names = self._get_symptom_names(symptom)

                for name in search_names:

                    pattern = r"\b" + re.escape(name) + r"\b"

                    if re.search(
                        pattern,
                        review,
                        flags=re.IGNORECASE
                    ):

                        normalized_name = name.casefold()

                        if normalized_name not in matched_names:
                            extracted_symptoms.append(name)
                            matched_names.add(normalized_name)

            return extracted_symptoms

        finally:
            db.close()
import re

from app.database.connection import SessionLocal
from app.database.models import MedicineNames


class MedicineExtractor:

    def _get_medicine_names(self, medicine):

        names = []

        if medicine.medicine_name:
            names.append(medicine.medicine_name)

        if medicine.generic_name:
            names.append(medicine.generic_name)

        # Extract aliases if available
        if medicine.aliases:
            aliases = medicine.aliases.split(",")

            names.extend(
                alias.strip()
                for alias in aliases
                if alias.strip()
            )

        return names

    def extract_medicines(self, review: str):

        db = SessionLocal()

        try:
            medicines = db.query(MedicineNames).filter(
                MedicineNames.is_active == True
            ).all()

            extracted_medicines = []
            matched_names = set()

            for medicine in medicines:

                search_names = self._get_medicine_names(medicine)

                for name in search_names:

                    pattern = (
                        r"\b" + re.escape(name) + r"\b"
                    )

                    if re.search(
                        pattern,
                        review,
                        flags=re.IGNORECASE
                    ):

                        normalized_name = name.casefold()

                        if normalized_name not in matched_names:
                            extracted_medicines.append(name)
                            matched_names.add(normalized_name)

            return extracted_medicines

        finally:
            db.close()
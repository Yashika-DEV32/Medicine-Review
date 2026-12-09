from app.database.connection import SessionLocal
from app.database.models import MedicineNames
class MedicineService:
    def save_medicines(self,medicines:list):
        db=SessionLocal()
        saved_count=0
        try:    
            for item in medicines:
                existing=db.query(MedicineNames).filter(MedicineNames.source==item["source"],MedicineNames.external_id==item["product_ndc"]).first()
                if existing:
                    continue
                medicine=MedicineNames(
                    medicine_name=item["medicine_name"],
                    generic_name=item["generic_name"],
                    manufacturer=item["manufacturer"],
                    dosage_form=item["dosage_form"],
                    external_id=item["product_ndc"],
                    source=item["source"]

                )
                db.add(medicine)
                saved_count+=1
            db.commit()
            return saved_count
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()
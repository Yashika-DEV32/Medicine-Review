# initialize databse tables
from app.database.connection import engine
from app.database.base import Base
from app.database.models import PredictionHistory,MedicineNames,SymptomNames

def initialize_database():
    #create table that doesnt already exist
    Base.metadata.create_all(bind=engine)
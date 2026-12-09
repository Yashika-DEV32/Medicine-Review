from sqlalchemy.orm import DeclarativeBase
class Base(DeclarativeBase): #all sqlcalchemy base model will inheit from this class
    pass
# it helps identify which python classes represents databse tables
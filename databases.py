from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base , sessionmaker , Session


DATABASE_URL ="mysql+pymysql://root:tyson432@localhost:3306/mydatabase"
Base=declarative_base()
engine=create_engine(DATABASE_URL)

Sessionlocal= sessionmaker(bind=engine)

def get_db():
    db= Sessionlocal()
    try:
        yield db
    finally: 
        db.close ()  


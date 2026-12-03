import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase

#load the database details from the env file
load_dotenv()

#create the mysql connection address
database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME")
)

#create the database engine
#check that the connection is working before using it
engine = create_engine(database_url, pool_pre_ping=True)

#create database sessions
SessionLocal = sessionmaker(bind=engine)

#create the base class for the database tables
class Base(DeclarativeBase):
    pass

#check if the database connection works
def check_connection():
    with engine.connect() as connection:
        #run a simple sql query
        result = connection.execute(text("SELECT 1"))

        #return the result of the query
        return result.scalar()
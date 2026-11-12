from database import Base, engine
from models import Assignment

#Create the assignments table in MySQL
Base.metadata.create_all(bind=engine)

print("StudyHub database tables created successfully!")

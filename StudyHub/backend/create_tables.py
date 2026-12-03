from database import Base, engine
from models import Assignment, StudySession

#create the assignments and study sessions tables
Base.metadata.create_all(bind=engine)
#display a message when the tables are created
print("StudyHub database tables created successfully!")
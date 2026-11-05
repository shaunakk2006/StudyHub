# command to get to backend folder cd .\StudyHub\backend
#all sources will be in the final report
from fastapi import FastAPI

#create the StudyHub application
app = FastAPI(title="StudyHub API")

#home 
@app.get("/")
def home():
    return {"message": "Welcome to StudyHub"}


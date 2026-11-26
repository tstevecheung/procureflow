from fastapi import FastAPI

from app.schemas.procurement_project import ProcurementProjectCreate

app = FastAPI()


@app.get("/")
def root():
    return {"message": "ProcureFlow API is running"}


@app.post("/procurement-projects")
def create_procurement_project(
    project: ProcurementProjectCreate
):
    return project

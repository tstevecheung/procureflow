from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "ProcureFlow API is running"}
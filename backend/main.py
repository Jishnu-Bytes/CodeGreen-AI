
from fastapi import FastAPI
from pydantic import BaseModel

from analyzer import analyze_code

# Create the FastAPI application
app = FastAPI(
    title="IntelliCode",
    description="Intelligent Code Analysis Platform",
    version="0.1.0"
)


# Define the structure of incoming requests
class CodeRequest(BaseModel):
    code: str
    language: str = "python"


# Check whether the API is running
@app.get("/")
def home():
    return {
        "project": "IntelliCode",
        "message": "API is running!"
    }


# Analyze submitted source code
@app.post("/analyze")
def analyze(request: CodeRequest):
    return analyze_code(
        request.code,
        request.language
    )

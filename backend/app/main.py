from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import health, quiz

app = FastAPI(title='Exam Practice Assistent - Phase A')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*']
)

app.include_router(health.router, prefix='/health', tags=['health'])
app.include_router(quiz.router, prefix='/quiz', tags=['quiz'])

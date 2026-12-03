import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres@localhost:5432/gym_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

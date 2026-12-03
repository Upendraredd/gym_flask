import os
from urllib.parse import quote_plus


def get_database_uri():
    """Use an explicit database URL, or build a PostgreSQL URL from env vars."""
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    password = os.getenv("POSTGRES_PASSWORD")
    if password:
        user = quote_plus(os.getenv("POSTGRES_USER", "postgres"))
        host = os.getenv("POSTGRES_HOST", "localhost")
        port = os.getenv("POSTGRES_PORT", "5432")
        database = os.getenv("POSTGRES_DB", "gym_db")
        return f"postgresql+psycopg://{user}:{quote_plus(password)}@{host}:{port}/{database}"

    return "sqlite:///gym.db"

class Config:
    SQLALCHEMY_DATABASE_URI = get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

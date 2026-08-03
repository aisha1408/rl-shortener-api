import os
import secrets
import string

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Load environment variables from the .env file
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set. Add it to your .env file.")

# Create the database engine and session factory
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class URLMapping(Base):
    """Database table that stores short codes and their original URLs."""

    __tablename__ = "url_mappings"

    id = Column(Integer, primary_key=True, index=True)
    short_code = Column(String(10), unique=True, index=True, nullable=False)
    original_url = Column(String(2048), nullable=False)


# Create tables if they do not exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(title="RL Shortener API")


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_url: str
    short_code: str
    original_url: str


def generate_short_code(length: int = 6) -> str:
    """Generate a random short code using letters and digits."""
    characters = string.ascii_letters + string.digits
    return "".join(secrets.choice(characters) for _ in range(length))


@app.post("/shorten", response_model=ShortenResponse)
def shorten_url(request: ShortenRequest):
    """Accept a long URL, save it, and return a shortened URL."""
    db = SessionLocal()
    try:
        original_url = str(request.url)

        # Keep generating codes until we find one that is not already used
        while True:
            short_code = generate_short_code()
            existing = db.query(URLMapping).filter(URLMapping.short_code == short_code).first()
            if not existing:
                break

        mapping = URLMapping(short_code=short_code, original_url=original_url)
        db.add(mapping)
        db.commit()
        db.refresh(mapping)

        # Build the full shortened URL (adjust the host/port if needed)
        short_url = f"http://localhost:8000/{short_code}"

        return ShortenResponse(
            short_url=short_url,
            short_code=short_code,
            original_url=original_url,
        )
    finally:
        db.close()


@app.get("/{short_code}")
def redirect_to_url(short_code: str):
    """Look up a short code and redirect to the original URL."""
    db = SessionLocal()
    try:
        mapping = db.query(URLMapping).filter(URLMapping.short_code == short_code).first()
        if not mapping:
            raise HTTPException(status_code=404, detail="Short URL not found")

        return RedirectResponse(url=mapping.original_url, status_code=307)
    finally:
        db.close()

# RL Shortener API

A simple URL shortener built with **FastAPI** and **PostgreSQL**. Send a long URL, get back a short link, and redirect visitors to the original page.

## What it does

- **POST /shorten** — Accepts a long URL, stores it in PostgreSQL, and returns a shortened URL.
- **GET /{short_code}** — Looks up the short code and redirects to the original URL.

## Prerequisites

- Python 3.10+
- PostgreSQL installed and running

## Setup

### 1. Create a virtual environment (recommended)

```bash
python -m venv venv
```

**Windows:**

```bash
venv\Scripts\activate
```

**macOS / Linux:**

```bash
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up PostgreSQL

Create a database for the app:

```sql
CREATE DATABASE url_shortener;
```

Copy `.env.example` to `.env` and update it with your PostgreSQL credentials:

```
DATABASE_URL=postgresql://postgres:password@localhost:5432/url_shortener
```

Replace `postgres`, `password`, `localhost`, and `5432` with your actual username, password, host, and port.

### 4. Run the API

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.

Interactive docs: `http://localhost:8000/docs`

## Example usage

### Shorten a URL

**Request:**

```bash
curl -X POST "http://localhost:8000/shorten" \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"https://www.example.com/some/very/long/path\"}"
```

**Response:**

```json
{
  "short_url": "http://localhost:8000/aB3xYz",
  "short_code": "aB3xYz",
  "original_url": "https://www.example.com/some/very/long/path"
}
```

### Visit a shortened URL

Open the `short_url` in your browser, or use curl:

```bash
curl -L "http://localhost:8000/aB3xYz"
```

You will be redirected to the original long URL.

## Project structure

```
.
├── main.py           # FastAPI app, database models, and endpoints
├── requirements.txt  # Python dependencies
├── .env              # Database connection string (not for production secrets)
└── README.md         # This file
```

## Notes

- Tables are created automatically on first run.
- Short codes are 6 random letters and digits.
- Change the host in `short_url` if you deploy the app elsewhere.

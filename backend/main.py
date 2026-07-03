"""
main.py — FastAPI service wrapping the Ashtakoota engine.

Run locally (free):
    pip install -r requirements.txt
    uvicorn main:app --reload --port 8000

Then POST to http://localhost:8000/match — see the example in README.md.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from jyotish_engine import BirthProfile, calculate_ashtakoota

app = FastAPI(title="Kundli Matching Engine")

# Allow the Next.js dev server (and your deployed frontend) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "*"],  # tighten this before going live
    allow_methods=["*"],
    allow_headers=["*"],
)


class ProfileIn(BaseModel):
    name: str
    dob: str                 # "YYYY-MM-DD"
    tob: str                 # "HH:MM" 24-hour, local time
    utc_offset_hours: float  # e.g. 5.5 for India
    latitude: float
    longitude: float


class MatchRequest(BaseModel):
    groom: ProfileIn
    bride: ProfileIn


@app.get("/")
def health():
    return {"status": "ok"}


@app.post("/match")
def match(req: MatchRequest):
    try:
        groom = BirthProfile(**req.groom.model_dump())
        bride = BirthProfile(**req.bride.model_dump())
        result = calculate_ashtakoota(groom, bride)
        return {
            "total_score": result.total_score,
            "max_score": result.max_score,
            "status": result.status,
            "breakdown": result.breakdown,
            "groom": result.profile_a_summary,
            "bride": result.profile_b_summary,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

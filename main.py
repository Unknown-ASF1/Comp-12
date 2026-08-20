import os
import urllib.parse
from datetime import datetime, timezone
from typing import Dict, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient

app = FastAPI(title="Project Nexus: Round 1 Assessment API")

# Enable CORS for local testing and live production deployment
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. MongoDB Atlas Credentials & URL Encoding
username = "codesmudit_db_user"
raw_password = "!PRZTke6rRgn@6K"  # Insert your raw Atlas password here
encoded_password = urllib.parse.quote_plus(raw_password)

MONGO_URI = os.getenv(
    "MONGO_URI",
    f"mongodb+srv://{username}:{encoded_password}@farmer.wjbh2xe.mongodb.net/?retryWrites=true&w=majority&appName=farmer"
)

client = AsyncIOMotorClient(MONGO_URI)
db = client["nexus_event_db"]
submissions_col = db["round1_submissions"]

# 2. Official SET A Answer Key
SET_A_ANSWER_KEY = {
    "Q1": "Large Language Model",
    "Q2": "Generative Pre-trained Transformer",
    "Q3": "John McCarthy",
    "Q4": "Supervised",
    "Q5": "OpenAI",
    "Q6": "B",
    "Q7": "B",
    "Q8": "C",
    "Q9": "C",
    "Q10": "B",
    "Q11": "B",
    "Q12": "B",
    "Q13": "C",
    "Q14": "C",
    "Q15": "C",
    "Q16": "C",
    "Q17": "B",
    "Q18": "B",
    "Q19": "B",
    "Q20": "B",
    "Q21": "B",
    "Q22": "C",
    "Q23": "B",
    "Q24": "B",
    "Q25": "B",
}

class QuizSubmission(BaseModel):
    team_id: str
    answers: Dict[str, Any]
    tab_switch_count: int
    submission_status: str = "NORMAL_COMPLETION"

def normalize_text(text: str) -> str:
    return "".join(text.lower().split())

@app.post("/api/submit-quiz")
async def submit_quiz(payload: QuizSubmission):
    team_id_clean = payload.team_id.strip().upper()
    if not team_id_clean:
        raise HTTPException(status_code=400, detail="Valid Team ID is required.")

    # Check for existing submission
    existing = await submissions_col.find_one({"team_id": team_id_clean})
    if existing:
        raise HTTPException(status_code=400, detail="This Team ID has already submitted.")

    # Score only the questions provided
    score = 0
    detailed_results = {}
    for q_id, correct_ans in SET_A_ANSWER_KEY.items():
        user_ans = str(payload.answers.get(q_id, "")).strip()
        is_correct = (
            user_ans.upper() == correct_ans.upper()
            or normalize_text(user_ans) == normalize_text(correct_ans)
        )
        if is_correct:
            score += 4  # 4 points per question = 100 max

        detailed_results[q_id] = {
            "user_answer": user_ans,
            "correct_answer": correct_ans,
            "is_correct": is_correct
        }

    record = {
        "team_id": team_id_clean,
        "set_version": "SET A",
        "score": score,
        "max_score": len(SET_A_ANSWER_KEY) * 4,
        "tab_switch_count": payload.tab_switch_count,
        "submission_status": payload.submission_status,
        "detailed_results": detailed_results,
        "submitted_at_utc": datetime.now(timezone.utc),
        "submitted_at_local": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    await submissions_col.insert_one(record)
    return {"status": "success", "score": score, "team_id": team_id_clean}
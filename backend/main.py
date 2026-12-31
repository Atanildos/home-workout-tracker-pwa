from datetime import date, timedelta
from typing import List, Optional

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="Home Workout Tracker API",
    description="REST API for managing strength/cardio workouts, body weight logs, calorie tracking, and consecutive-day streaks.",
    version="1.0.0",
)

# Allows requests from the PWA hosted on GitHub Pages
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------
class StrengthExercise(BaseModel):
    name: str = Field(..., examples=["Push-ups"])
    muscle_group: str = Field(..., examples=["Chest"])
    sets: int = Field(..., ge=1, examples=[4])
    reps: int = Field(..., ge=1, examples=[12])
    load_kg: float = Field(0.0, ge=0.0, examples=[10.0])
    completed: bool = False


class CardioExercise(BaseModel):
    name: str = Field(..., examples=["Stationary Bike"])
    duration_minutes: int = Field(..., ge=1, examples=[30])
    calories_burned: float = Field(..., ge=0.0, examples=[250.0])
    completed: bool = False


class WorkoutSessionCreate(BaseModel):
    workout_date: date = Field(default_factory=date.today)
    title: str = Field(..., examples=["Upper Body & Cardio"])
    total_duration_minutes: int = Field(..., ge=1, examples=[55])
    strength_exercises: List[StrengthExercise] = []
    cardio_exercises: List[CardioExercise] = []
    notes: Optional[str] = None


class WorkoutSession(WorkoutSessionCreate):
    id: int
    total_calories: float


class BodyWeightLog(BaseModel):
    log_date: date = Field(default_factory=date.today)
    weight_kg: float = Field(..., gt=0.0, examples=[78.5])


class StreakSummary(BaseModel):
    current_streak_days: int
    longest_streak_days: int
    total_workouts: int
    total_calories_burned: float


# ---------------------------------------------------------------------------
# In-memory storage (ready to be swapped with Firebase Admin SDK / Firestore)
# ---------------------------------------------------------------------------
workouts_db: List[WorkoutSession] = []
weight_logs_db: List[BodyWeightLog] = []
_next_id = 1


# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------
def calculate_streak(dates: List[date]) -> tuple[int, int]:
    """Calculates current and longest consecutive-day workout streaks."""
    if not dates:
        return 0, 0

    unique_dates = sorted(set(dates))
    today = date.today()

    # Longest streak
    longest = 1
    run = 1
    for i in range(1, len(unique_dates)):
        if unique_dates[i] == unique_dates[i - 1] + timedelta(days=1):
            run += 1
            longest = max(longest, run)
        else:
            run = 1

    # Current streak (must include today or yesterday)
    current = 0
    last_day = unique_dates[-1]
    if last_day in (today, today - timedelta(days=1)):
        current = 1
        for i in range(len(unique_dates) - 2, -1, -1):
            if unique_dates[i] == unique_dates[i + 1] - timedelta(days=1):
                current += 1
            else:
                break

    return current, longest


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "home-workout-tracker-api"}


@app.post(
    "/workouts",
    response_model=WorkoutSession,
    status_code=status.HTTP_201_CREATED,
    tags=["Workouts"],
)
def create_workout(payload: WorkoutSessionCreate):
    global _next_id
    total_cal = sum(c.calories_burned for c in payload.cardio_exercises)
    session = WorkoutSession(
        id=_next_id,
        total_calories=round(total_cal, 2),
        **payload.model_dump(),
    )
    workouts_db.append(session)
    _next_id += 1
    return session


@app.get("/workouts", response_model=List[WorkoutSession], tags=["Workouts"])
def list_workouts():
    return sorted(workouts_db, key=lambda w: w.workout_date, reverse=True)


@app.get("/workouts/{workout_id}", response_model=WorkoutSession, tags=["Workouts"])
def get_workout(workout_id: int):
    for w in workouts_db:
        if w.id == workout_id:
            return w
    raise HTTPException(status_code=404, detail="Workout session not found.")


@app.delete(
    "/workouts/{workout_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Workouts"],
)
def delete_workout(workout_id: int):
    for idx, w in enumerate(workouts_db):
        if w.id == workout_id:
            workouts_db.pop(idx)
            return
    raise HTTPException(status_code=404, detail="Workout session not found.")


@app.post(
    "/weight-logs",
    response_model=BodyWeightLog,
    status_code=status.HTTP_201_CREATED,
    tags=["Progress"],
)
def log_body_weight(payload: BodyWeightLog):
    weight_logs_db.append(payload)
    return payload


@app.get("/weight-logs", response_model=List[BodyWeightLog], tags=["Progress"])
def list_body_weight_logs():
    return sorted(weight_logs_db, key=lambda entry: entry.log_date)


@app.get("/stats/summary", response_model=StreakSummary, tags=["Analytics"])
def get_stats_summary():
    current_streak, longest_streak = calculate_streak(
        [w.workout_date for w in workouts_db]
    )
    total_calories = sum(w.total_calories for w in workouts_db)
    return StreakSummary(
        current_streak_days=current_streak,
        longest_streak_days=longest_streak,
        total_workouts=len(workouts_db),
        total_calories_burned=round(total_calories, 2),
    )

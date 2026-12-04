from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .schemas import AnalyzeRequest, AnalyzeResponse
from .services import StudentFlowEngine, UnrecognisedSkillsError

engine: StudentFlowEngine | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global engine
    engine = StudentFlowEngine()
    yield
    engine = None


app = FastAPI(title="StudentFlow API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest):
    cleaned_skills = [s.strip() for s in payload.skills if s.strip()]
    if not cleaned_skills:
        raise HTTPException(status_code=422, detail="At least one skill is required")
    if any(len(s) > 50 for s in cleaned_skills):
        raise HTTPException(status_code=422, detail="Each skill must be at most 50 characters")

    if engine is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        return engine.analyze(cleaned_skills)
    except UnrecognisedSkillsError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

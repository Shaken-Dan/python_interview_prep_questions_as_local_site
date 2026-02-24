from fastapi import APIRouter, HTTPException, Query, Request
from app.schemas.questions import Question, QuestionList

router = APIRouter(prefix="/api", tags=["questions"])

def _get_store(request: Request):
    return request.app.state.store

@router.get("/questions", response_model=QuestionList)
async def get_questions(
    request: Request,
    topic: str | None = Query(default=None),
    subtopic: str | None = Query(default=None),
) -> QuestionList:
    store = _get_store(request)
    questions: list[Question] = store["questions"]

    if topic:
        questions = [q for q in questions if q.topic == topic]
    if subtopic:
        questions = [q for q in questions if q.subtopic == subtopic]

    return QuestionList(total=len(questions), questions=questions)

@router.get("/questions/{question_id}", response_model=Question)
async def get_question(request: Request, question_id: int) -> Question:
    """Return a single question by its ID."""
    store = _get_store(request)
    questions: list[Question] = store["questions"]

    # questions are 1-indexed and ordered, so try direct lookup first
    if 1 <= question_id <= len(questions):
        q = questions[question_id - 1]
        if q.id == question_id:
            return q

    # fallback linear scan in case of gaps
    for q in questions:
        if q.id == question_id:
            return q

    raise HTTPException(status_code=404, detail=f"Question {question_id} not found")
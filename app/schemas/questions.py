from pydantic import BaseModel, Field


class Question(BaseModel):
    id: int
    title: str
    answer: str
    topic: str
    subtopic: str
    answer_html: str = Field(default="")


class QuestionList(BaseModel):
    total: int
    questions: list[Question]
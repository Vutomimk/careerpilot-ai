from pydantic import BaseModel, Field


class ChatConversationCreate(BaseModel):
    cv_id: str
    title: str | None = Field(default=None, max_length=160)


class ChatMessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000)

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()


class MessageIn(BaseModel):
    message: str


@router.post('/message')
def respond(msg: MessageIn):
    # placeholder echo/chat
    return {"reply": "This is a stub. You asked: " + msg.message}

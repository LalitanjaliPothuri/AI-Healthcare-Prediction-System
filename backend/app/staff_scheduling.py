from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict

router = APIRouter()


class ScheduleIn(BaseModel):
    date: str


@router.get('/')
def status():
    return {"module": "staff_scheduling"}


@router.post('/suggest')
def suggest_schedule(payload: ScheduleIn):
    # placeholder suggestion
    return {"suggested_shifts": [{"staff_id": 1, "shift": "morning"}, {"staff_id": 2, "shift": "night"}]}

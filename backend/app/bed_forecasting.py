from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()


class BedForecastIn(BaseModel):
    days: int


@router.get('/')
def status():
    return {"module": "bed_forecasting"}


@router.post('/forecast')
def forecast(payload: BedForecastIn):
    # placeholder simple forecast
    return {"predicted_bed_need_next_days": [10 for _ in range(payload.days)]}

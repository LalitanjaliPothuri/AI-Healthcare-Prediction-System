from fastapi import APIRouter
from typing import Dict, Any

router = APIRouter()


@router.post('/analyze')
def analyze_report(report: Dict[str, Any]):
    # placeholder analysis
    return {"alerts": ["high_cholesterol"], "summary": "Requires follow-up"}

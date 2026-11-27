from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def home():
    return {"app": "AI Healthcare Platform", "version": "0.1"}

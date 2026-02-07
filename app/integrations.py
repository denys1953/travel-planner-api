import httpx
from fastapi import HTTPException
from app.config import settings


async def validate_artwork(external_id: int):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{settings.ART_API_URL}/{external_id}", timeout=5.0
            )
            if response.status_code != 200:
                raise HTTPException(
                    status_code=400, detail=f"Artwork {external_id} not found"
                )
            return response.json()
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Art Institute API is down")

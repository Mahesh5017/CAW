from datetime import datetime
from typing import List

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .config import settings
from .database import get_db, engine
from .models import Link, Base
from .schemas import LinkCreate, LinkResponse
from .services import create_link, get_link_by_code, list_links

app = FastAPI()


@app.on_event("startup")
async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
def health_check():
    return {"ok": True}


@app.post("/links", response_model=LinkResponse, status_code=status.HTTP_201_CREATED)
async def create_link_endpoint(link: LinkCreate, db: AsyncSession = Depends(get_db)):
    if link.expires_at is not None and link.expires_at <= datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="expires_at must be in the future")
    created = await create_link(db, None, link.long_url, link.expires_at, link.tags)
    return created


@app.get("/links", response_model=List[LinkResponse])
async def list_links_endpoint(limit: int = 20, offset: int = 0, db: AsyncSession = Depends(get_db)):
    links = await list_links(db, limit=limit, offset=offset)
    return links


@app.get("/links/{link_id}", response_model=LinkResponse)
async def get_link_by_id(link_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Link).where(Link.id == link_id))
    link = result.scalar_one_or_none()
    if not link:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")
    return link


@app.get("/r/{code}")
async def redirect_link(code: str, db: AsyncSession = Depends(get_db)):
    link = await get_link_by_code(db, code)
    if not link:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")
    return RedirectResponse(url=link.long_url, status_code=status.HTTP_302_FOUND)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.port, reload=True)

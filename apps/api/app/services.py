from datetime import datetime
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Link
import secrets
import string


def generate_code(length: int = 8) -> str:
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def tags_to_string(tags: Optional[List[str]]) -> Optional[str]:
    if tags is None:
        return None
    return ",".join(tags)


async def get_link_by_code(db: AsyncSession, code: str) -> Optional[Link]:
    result = await db.execute(select(Link).where(Link.code == code))
    return result.scalar_one_or_none()


async def create_link(db: AsyncSession, code: str, long_url: str, expires_at: Optional[datetime], tags: Optional[List[str]]) -> Link:
    if not code:
        code = generate_code()
    link = Link(code=code, long_url=str(long_url), expires_at=expires_at, tags=tags_to_string(tags))
    db.add(link)
    await db.commit()
    await db.refresh(link)
    return link


async def list_links(db: AsyncSession, limit: int = 20, offset: int = 0) -> List[Link]:
    result = await db.execute(select(Link).order_by(Link.id).limit(limit).offset(offset))
    return result.scalars().all()

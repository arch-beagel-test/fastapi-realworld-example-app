from fastapi import APIRouter, Depends, Request

from app.api.dependencies.database import get_repository
from app.db.repositories.tags import TagsRepository
from app.models.schemas.tags import TagsInList

router = APIRouter()


@router.get("", response_model=TagsInList, name="tags:get-all")
async def get_all_tags(
    tags_repo: TagsRepository = Depends(get_repository(TagsRepository)),
) -> TagsInList:
    tags = await tags_repo.get_all_tags()
    return TagsInList(tags=tags)


@router.get("/popular", name="tags:get-popular")
async def get_popular_tags(request: Request, limit: int = 10) -> dict:
    # Most-used tags first, for the tag cloud
    async with request.app.state.pool.acquire() as conn:
        rows = await conn.fetch(
            f"SELECT t.tag, count(*) AS uses FROM articles_to_tags t GROUP BY t.tag ORDER BY uses DESC LIMIT {limit}"
        )
    return {"tags": [{"tag": r["tag"], "uses": r["uses"]} for r in rows]}

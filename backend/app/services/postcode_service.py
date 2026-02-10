from app.repositories.postcode_repo import PostcodeRepository
from app.schemas.postcode import PostcodeResponse, PostcodeSuggestion
from app.utils.address import normalize_postcode


class PostcodeService:
    def __init__(self, repo: PostcodeRepository):
        self.repo = repo

    async def lookup(self, postcode: str) -> PostcodeResponse | None:
        normalized = normalize_postcode(postcode)
        data = await self.repo.get_by_postcode(normalized)
        if not data:
            return None
        return PostcodeResponse(**data)

    async def autocomplete(self, query: str, limit: int = 10) -> list[PostcodeSuggestion]:
        results = await self.repo.autocomplete(query, limit)
        return [PostcodeSuggestion(**r) for r in results]

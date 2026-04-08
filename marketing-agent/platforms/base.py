from abc import ABC, abstractmethod


class BasePlatform(ABC):
    @abstractmethod
    async def post(self, content: str, image_path: str | None) -> str:
        """포스팅 후 URL 반환"""
        ...

    @abstractmethod
    async def get_stats(self, post_url: str) -> dict:
        """조회수, 좋아요 반환"""
        ...

import httpx
from platforms.base import BasePlatform
import config


class InstagramPlatform(BasePlatform):
    GRAPH_URL = "https://graph.facebook.com/v19.0"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=60)
        self.token = config.META_ACCESS_TOKEN
        self.ig_id = config.INSTAGRAM_BUSINESS_ID

    async def post(self, content: str, image_path: str | None) -> str:
        if not image_path:
            raise ValueError("Instagram 포스팅에는 이미지가 필요합니다.")
        media_id = await self._create_media(content, image_path)
        post_id = await self._publish_media(media_id)
        return f"https://www.instagram.com/p/{post_id}/"

    async def _create_media(self, caption: str, image_path: str) -> str:
        with open(image_path, "rb") as f:
            resp = await self.client.post(
                f"{self.GRAPH_URL}/{self.ig_id}/media",
                data={"caption": caption, "access_token": self.token},
                files={"image": f}
            )
        resp.raise_for_status()
        return resp.json()["id"]

    async def _publish_media(self, media_id: str) -> str:
        resp = await self.client.post(
            f"{self.GRAPH_URL}/{self.ig_id}/media_publish",
            data={"creation_id": media_id, "access_token": self.token}
        )
        resp.raise_for_status()
        return resp.json()["id"]

    async def get_stats(self, post_url: str) -> dict:
        post_id = post_url.rstrip("/").split("/")[-1]
        resp = await self.client.get(
            f"{self.GRAPH_URL}/{post_id}/insights",
            params={
                "metric": "impressions,likes_count",
                "access_token": self.token
            }
        )
        if resp.status_code != 200:
            return {"views": 0, "likes": 0}
        data = resp.json().get("data", [])
        stats = {item["name"]: item["values"][0]["value"] for item in data}
        return {
            "views": stats.get("impressions", 0),
            "likes": stats.get("likes_count", 0)
        }

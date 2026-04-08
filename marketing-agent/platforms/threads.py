import httpx
from platforms.base import BasePlatform
import config


class ThreadsPlatform(BasePlatform):
    GRAPH_URL = "https://graph.threads.net/v1.0"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=60)
        self.token = config.META_ACCESS_TOKEN
        self.user_id = config.THREADS_USER_ID

    async def post(self, content: str, image_path: str | None) -> str:
        container_id = await self._create_container(content, image_path)
        post_id = await self._publish_container(container_id)
        return f"https://www.threads.net/@post/{post_id}"

    async def _create_container(self, text: str, image_path: str | None) -> str:
        data = {"text": text, "access_token": self.token}
        if image_path:
            data["media_type"] = "IMAGE"
            with open(image_path, "rb") as f:
                resp = await self.client.post(
                    f"{self.GRAPH_URL}/{self.user_id}/threads",
                    data=data,
                    files={"image": f}
                )
        else:
            resp = await self.client.post(
                f"{self.GRAPH_URL}/{self.user_id}/threads",
                data=data
            )
        resp.raise_for_status()
        return resp.json()["id"]

    async def _publish_container(self, container_id: str) -> str:
        resp = await self.client.post(
            f"{self.GRAPH_URL}/{self.user_id}/threads_publish",
            data={"creation_id": container_id, "access_token": self.token}
        )
        resp.raise_for_status()
        return resp.json()["id"]

    async def get_stats(self, post_url: str) -> dict:
        return {"views": 0, "likes": 0}

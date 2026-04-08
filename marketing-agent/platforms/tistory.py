import httpx
from platforms.base import BasePlatform
import config


class TistoryPlatform(BasePlatform):
    BASE_URL = "https://www.tistory.com/apis"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30)
        self.token = config.TISTORY_ACCESS_TOKEN
        self.blog = config.TISTORY_BLOG_NAME

    async def post(self, content: str, image_path: str | None) -> str:
        image_url = None
        if image_path:
            image_url = await self._upload_image(image_path)

        body = content
        if image_url:
            body = f'<img src="{image_url}"/>\n\n{content}'

        resp = await self.client.post(
            f"{self.BASE_URL}/post/write",
            params={
                "access_token": self.token,
                "output": "json",
                "blogName": self.blog,
                "title": content.split("\n")[0][:50],
                "content": body,
                "visibility": 3,
            }
        )
        resp.raise_for_status()
        data = resp.json()
        return data["tistory"]["item"]["url"]

    async def _upload_image(self, image_path: str) -> str:
        with open(image_path, "rb") as f:
            resp = await self.client.post(
                f"{self.BASE_URL}/post/attach",
                params={
                    "access_token": self.token,
                    "blogName": self.blog,
                    "output": "json"
                },
                files={"uploadedfile": f}
            )
        resp.raise_for_status()
        return resp.json()["tistory"]["url"]

    async def get_stats(self, post_url: str) -> dict:
        return {"views": 0, "likes": 0}

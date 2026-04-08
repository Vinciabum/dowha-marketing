import aiosqlite
from datetime import datetime


class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None

    async def init(self):
        self.conn = await aiosqlite.connect(self.db_path)
        self.conn.row_factory = aiosqlite.Row
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                platform TEXT NOT NULL,
                content TEXT,
                image_path TEXT,
                status TEXT DEFAULT 'pending',
                url TEXT,
                scheduled_at TEXT,
                posted_at TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER REFERENCES posts(id),
                views INTEGER DEFAULT 0,
                likes INTEGER DEFAULT 0,
                collected_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # 승인된 우수 포스팅 예시 저장 (RAG 학습용)
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS approved_examples (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                platform TEXT NOT NULL,
                content TEXT NOT NULL,
                score INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await self.conn.commit()

    async def save_approved_example(self, topic: str, platform: str, content: str):
        await self.conn.execute(
            "INSERT INTO approved_examples (topic, platform, content) VALUES (?, ?, ?)",
            (topic, platform, content)
        )
        await self.conn.commit()

    async def get_approved_examples(self, platform: str, topic: str, limit: int = 3) -> list[str]:
        async with self.conn.execute(
            """SELECT content FROM approved_examples
               WHERE platform=? AND topic=?
               ORDER BY score DESC, created_at DESC LIMIT ?""",
            (platform, topic, limit)
        ) as cursor:
            rows = await cursor.fetchall()
            return [r["content"] for r in rows]

    async def update_example_score(self, platform: str, topic: str, delta: int = 1):
        """성과 기반으로 최근 예시 점수 업데이트"""
        await self.conn.execute(
            """UPDATE approved_examples SET score = score + ?
               WHERE platform=? AND topic=?
               AND id = (SELECT id FROM approved_examples
                         WHERE platform=? AND topic=?
                         ORDER BY created_at DESC LIMIT 1)""",
            (delta, platform, topic, platform, topic)
        )
        await self.conn.commit()

    async def save_post(self, topic: str, platform: str, content: str,
                        status: str = "pending", image_path: str = None,
                        scheduled_at: str = None) -> int:
        cursor = await self.conn.execute(
            """INSERT INTO posts (topic, platform, content, image_path, status, scheduled_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (topic, platform, content, image_path, status, scheduled_at)
        )
        await self.conn.commit()
        return cursor.lastrowid

    async def get_post(self, post_id: int) -> dict:
        async with self.conn.execute(
            "SELECT * FROM posts WHERE id = ?", (post_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def update_post_status(self, post_id: int, status: str,
                                  url: str = None):
        posted_at = datetime.now().isoformat() if status == "posted" else None
        await self.conn.execute(
            "UPDATE posts SET status=?, url=?, posted_at=? WHERE id=?",
            (status, url, posted_at, post_id)
        )
        await self.conn.commit()

    async def get_pending_scheduled(self) -> list:
        async with self.conn.execute(
            """SELECT * FROM posts WHERE status='scheduled'
               AND scheduled_at <= datetime('now')"""
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    async def save_analytics(self, post_id: int, views: int, likes: int):
        await self.conn.execute(
            "INSERT INTO analytics (post_id, views, likes) VALUES (?, ?, ?)",
            (post_id, views, likes)
        )
        await self.conn.commit()

    async def get_recent_posts(self, limit: int = 10) -> list:
        async with self.conn.execute(
            "SELECT * FROM posts ORDER BY created_at DESC LIMIT ?", (limit,)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    async def close(self):
        if self.conn:
            await self.conn.close()

import pytest
import os
from storage.database import Database

DB_TEST_PATH = "test_marketing.db"


@pytest.fixture
async def db():
    database = Database(DB_TEST_PATH)
    await database.init()
    yield database
    await database.close()
    if os.path.exists(DB_TEST_PATH):
        os.remove(DB_TEST_PATH)


@pytest.mark.asyncio
async def test_init_creates_tables(db):
    async with db.conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='posts'"
    ) as cursor:
        row = await cursor.fetchone()
    assert row is not None


@pytest.mark.asyncio
async def test_save_and_get_post(db):
    post_id = await db.save_post(
        topic="증명사진",
        platform="tistory",
        content="테스트 내용",
        status="pending"
    )
    post = await db.get_post(post_id)
    assert post["topic"] == "증명사진"
    assert post["platform"] == "tistory"
    assert post["status"] == "pending"


@pytest.mark.asyncio
async def test_update_post_status(db):
    post_id = await db.save_post("프로필사진", "instagram", "내용", "pending")
    await db.update_post_status(post_id, "posted", url="https://instagram.com/p/abc")
    post = await db.get_post(post_id)
    assert post["status"] == "posted"
    assert post["url"] == "https://instagram.com/p/abc"

import pytest
from unittest.mock import AsyncMock
from harness.retry import with_retry


@pytest.mark.asyncio
async def test_succeeds_on_first_try():
    func = AsyncMock(return_value="ok")
    result = await with_retry(func, max_attempts=3)
    assert result == "ok"
    assert func.call_count == 1


@pytest.mark.asyncio
async def test_retries_on_failure_then_succeeds():
    func = AsyncMock(side_effect=[Exception("err"), Exception("err"), "ok"])
    result = await with_retry(func, max_attempts=3, base_delay=0)
    assert result == "ok"
    assert func.call_count == 3


@pytest.mark.asyncio
async def test_raises_after_max_attempts():
    func = AsyncMock(side_effect=Exception("always fails"))
    with pytest.raises(Exception, match="always fails"):
        await with_retry(func, max_attempts=3, base_delay=0)
    assert func.call_count == 3

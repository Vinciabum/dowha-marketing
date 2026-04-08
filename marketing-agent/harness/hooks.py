from typing import Callable
import asyncio

_hooks: dict[str, list[Callable]] = {}


def on(event: str):
    """이벤트 훅 등록 데코레이터"""
    def decorator(func: Callable):
        _hooks.setdefault(event, []).append(func)
        return func
    return decorator


async def emit(event: str, **kwargs):
    """이벤트 발생 — 등록된 훅 모두 실행"""
    for handler in _hooks.get(event, []):
        if asyncio.iscoroutinefunction(handler):
            await handler(**kwargs)
        else:
            handler(**kwargs)


# 표준 이벤트 이름 상수
POST_SUCCESS = "post_success"
POST_FAILED = "post_failed"
POST_SCHEDULED = "post_scheduled"
PREVIEW_READY = "preview_ready"

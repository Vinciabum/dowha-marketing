from content.templates import tistory, instagram, threads

_REGISTRY = {
    "tistory": tistory.PROMPTS,
    "instagram": instagram.PROMPTS,
    "threads": threads.PROMPTS,
}


def get_prompt(platform: str, topic: str) -> str:
    prompts = _REGISTRY.get(platform, {})
    return prompts.get(topic, prompts.get("default", ""))

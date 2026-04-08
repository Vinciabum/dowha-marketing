import anthropic
import asyncio
from content.templates.base import get_prompt
from content.brand import BRAND_CONTEXT, PLATFORM_STYLE
import config

client = anthropic.AsyncAnthropic(api_key=config.ANTHROPIC_API_KEY)


async def generate_content(platform: str, topic: str, examples: list[str] = None) -> str:
    """
    3단계 품질 최적화:
    1단계: 브랜드 컨텍스트 + 예시 주입 (Feedforward)
    2단계: 초안 생성
    3단계: 자기 비평 후 최종본 생성 (Self-Critique Loop)
    """
    base_prompt = get_prompt(platform, topic)
    style = PLATFORM_STYLE.get(platform, {})

    # 1단계: 브랜드 컨텍스트 + 승인된 예시 주입
    context_block = f"""
[브랜드 정보]
{BRAND_CONTEXT}

[이 플랫폼 스타일]
- 톤: {style.get('tone', '')}
- 길이: {style.get('length', '')}
- 구조: {style.get('structure', '')}
- CTA: {style.get('cta', '')}
"""

    example_block = ""
    if examples:
        example_block = "\n[실제로 잘 된 포스팅 예시 — 이 스타일을 참고하세요]\n"
        for i, ex in enumerate(examples, 1):
            example_block += f"\n예시 {i}:\n{ex[:400]}\n"

    full_prompt = context_block + example_block + "\n" + base_prompt

    # 2단계: 초안 생성
    draft_response = await client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[{"role": "user", "content": full_prompt}]
    )
    draft = draft_response.content[0].text

    # 3단계: 자기 비평 → 최종본
    critique_prompt = f"""다음 {platform} 마케팅 글의 초안을 검토하고 개선된 최종본을 작성하세요.

[초안]
{draft}

[검토 기준]
- 브랜드 톤과 일치하는가?
- 타겟 고객의 감정에 공감하는가?
- CTA가 자연스럽게 포함되어 있는가?
- {style.get('length', '')} 길이를 지키는가?
- 뻔하거나 기계적인 문장은 없는가?

개선된 최종본만 출력하세요. 설명이나 부연은 불필요합니다."""

    final_response = await client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[{"role": "user", "content": critique_prompt}]
    )
    return final_response.content[0].text


async def generate_all(topic: str, platforms: list[str], db=None) -> dict[str, str]:
    """모든 플랫폼 병렬 생성 — DB가 있으면 승인된 예시 활용"""
    async def _generate(platform: str) -> str:
        examples = []
        if db:
            examples = await db.get_approved_examples(platform, topic, limit=3)
        return await generate_content(platform, topic, examples)

    tasks = {p: _generate(p) for p in platforms}
    results = await asyncio.gather(*tasks.values(), return_exceptions=True)
    return {
        platform: result if not isinstance(result, Exception) else ""
        for platform, result in zip(tasks.keys(), results)
    }

import os
import random
import google.generativeai as genai
import config

genai.configure(api_key=config.GOOGLE_AI_API_KEY)

SAMPLE_DIR = "samples"


async def get_image(topic: str, source: str, uploaded_path: str = None) -> str | None:
    if source == "upload" and uploaded_path:
        return uploaded_path
    if source == "ai":
        return await _generate_gemini_image(topic)
    return _pick_sample(topic)


async def _generate_gemini_image(topic: str) -> str | None:
    try:
        model = genai.ImageGenerationModel("imagen-3.0-generate-002")
        prompt = (
            f"Professional photography studio portrait for {topic}, "
            "Korean style, clean white background, high quality, photorealistic"
        )
        response = model.generate_images(prompt=prompt, number_of_images=1)
        if response.images:
            path = f"/tmp/gemini_{topic}.png"
            response.images[0].save(path)
            return path
    except Exception as e:
        print(f"Gemini 이미지 생성 실패: {e}")
    return _pick_sample(topic)  # 실패 시 샘플로 폴백


def _pick_sample(topic: str) -> str | None:
    topic_dir = os.path.join(SAMPLE_DIR, topic)
    if not os.path.exists(topic_dir):
        return None
    images = [
        os.path.join(topic_dir, f)
        for f in os.listdir(topic_dir)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ]
    return random.choice(images) if images else None

import base64
from datetime import datetime
import importlib
import json
import os
from typing import Any

import requests


PROMPT = """你是“通知截图 → 待办 Markdown”的信息提取助手。

请从图片中提取并整理出最适合做待办的一句话主题，以及一句话摘要，输出 **严格 JSON**：
{
  "topic": "各党支部在群内报送学习教育动态数据",
  "summary": "各党支部需在群内报送学习教育动态数据，说明学习计划制定情况"
}

强约束：
1) 只输出 JSON，不要任何多余文字、解释、代码块标记。
2) topic：用于标题/待办的一句话主题，尽量用“动作+对象+要求”的表达（例如“在群内报送…数据/提交…材料/参加…活动”），避免空泛词（如“党建活动”“通知”）。
3) summary：一句话摘要，补充关键要求（提交方式/对象/截至时间/格式要求等），控制在 60 字以内。
"""


def _encode_image(image_path: str) -> str:
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def _current_mmdd() -> str:
    return datetime.now().strftime("%m%d")


def _fallback_result() -> dict[str, str]:
    return {
        "date_mmdd": _current_mmdd(),
        "topic": "未识别主题",
        "summary": "未能成功解析图片内容，请手动补充。",
    }


def _parse_json_content(content: str) -> dict[str, Any]:
    text = content.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3:
            text = "\n".join(lines[1:-1]).strip()
    return json.loads(text)


def _extract_openai(image_path: str) -> dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing.")

    base64_image = _encode_image(image_path)
    payload: dict[str, Any] = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        },
                    },
                ],
            }
        ],
        "temperature": 0.1,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers=headers,
        data=json.dumps(payload),
        timeout=40,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    return _parse_json_content(content)


def _extract_zhipu(image_path: str) -> dict[str, Any]:
    api_key = os.getenv("ZHIPU_API_KEY", "").strip()
    if not api_key:
        raise ValueError("ZHIPU_API_KEY is missing.")

    base64_image = _encode_image(image_path)
    model = os.getenv("ZHIPU_MODEL", "glm-4.6v-flash")

    zai_module = importlib.import_module("zai")
    zhipu_client_cls = getattr(zai_module, "ZhipuAiClient")
    client = zhipu_client_cls(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": base64_image
                        },
                    },
                    {"type": "text", "text": PROMPT},
                ],
            }
        ],
        thinking={"type": "enabled"},
        temperature=0.1,
        max_tokens=4096,
    )
    content = response.choices[0].message.content
    return _parse_json_content(content)


def extract_notice_fields(image_path: str) -> dict[str, str]:
    provider = os.getenv("LLM_PROVIDER", "zhipu").strip().lower()

    try:
        if provider == "zhipu":
            parsed = _extract_zhipu(image_path)
        else:
            parsed = _extract_openai(image_path)
    except Exception:
        return _fallback_result()

    date_mmdd = _current_mmdd()
    topic = str(parsed.get("topic", "")).strip()
    summary = str(parsed.get("summary", "")).strip()
    if not topic:
        topic = "未识别主题"
    if not summary:
        summary = "未能成功解析图片内容，请手动补充。"

    return {
        "date_mmdd": date_mmdd,
        "topic": topic,
        "summary": summary,
    }

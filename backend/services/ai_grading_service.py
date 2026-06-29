import json
from dataclasses import dataclass

import httpx

from backend.models.question import Question
from backend.models.system_settings import SystemSettings
from backend.services.content_text import (
    extract_plain_text,
    format_fill_reference_answer,
    format_fill_user_answer,
    normalize_base_url,
)

SYSTEM_PROMPT = """你是本地刷题软件的阅卷助手。请根据题干、参考答案和用户答案判断是否正确。
要求：
1. 对数学公式、代数表达式，接受等价写法（如 b^2-4ac 与 b²-4ac、-4ac+b^2）。
2. 对简答题，关注核心要点是否覆盖，不要求字面完全一致。
3. 仅返回 JSON，不要输出其它文字。
JSON 格式：{"is_correct": true/false, "score": 0-100, "feedback": "简短中文评语"}"""


@dataclass
class AiGradeResult:
    is_correct: bool
    score: int
    feedback: str


def is_anthropic_api(base_url: str) -> bool:
    return "/anthropic" in normalize_base_url(base_url).lower()


def _openai_chat_url(base_url: str) -> str:
    base = normalize_base_url(base_url)
    if base.endswith("/v1"):
        return f"{base}/chat/completions"
    return f"{base}/chat/completions"


def _anthropic_messages_url(base_url: str) -> str:
    return f"{normalize_base_url(base_url)}/v1/messages"


def _extract_message_text(body: dict, anthropic: bool) -> str:
    if anthropic:
        blocks = body.get("content") or []
        parts = []
        for block in blocks:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text") or "")
        text = "".join(parts).strip()
        if not text:
            raise ValueError("AI 返回内容为空")
        return text
    try:
        return body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError("AI 返回格式无法解析") from exc


def _build_user_prompt(question: Question, user_answer: str) -> str:
    stem = extract_plain_text(question.stem)
    ref = (
        format_fill_reference_answer(question.answer)
        if question.type == "fill"
        else extract_plain_text(question.answer)
    )
    user = (
        format_fill_user_answer(user_answer)
        if question.type == "fill"
        else extract_plain_text(user_answer) or user_answer.strip()
    )
    analysis = extract_plain_text(question.analysis or "")
    type_label = {"fill": "填空题", "short": "简答题"}.get(question.type, question.type)
    parts = [
        f"题型：{type_label}",
        f"题干：{stem}",
        f"参考答案：{ref or '（无）'}",
        f"用户答案：{user}",
    ]
    if analysis:
        parts.append(f"解析（供参考）：{analysis}")
    parts.append("请阅卷并返回 JSON。")
    return "\n".join(parts)


def _parse_ai_response(content: str) -> AiGradeResult:
    text = (content or "").strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].strip()
    data = json.loads(text)
    is_correct = bool(data.get("is_correct"))
    score = int(data.get("score", 100 if is_correct else 0))
    score = max(0, min(100, score))
    feedback = str(data.get("feedback") or "").strip()
    if not feedback:
        feedback = "回答正确。" if is_correct else "回答不正确，请对照参考答案。"
    if not is_correct and score >= 80:
        is_correct = True
    if is_correct and score < 60:
        score = max(score, 60)
    return AiGradeResult(is_correct=is_correct, score=score, feedback=feedback)


def _post_llm(
    *,
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int,
    timeout: float,
    json_mode: bool,
) -> str:
    anthropic = is_anthropic_api(base_url)
    if anthropic:
        url = _anthropic_messages_url(base_url)
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
            "temperature": 0.1,
        }
    else:
        url = _openai_chat_url(base_url)
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.1,
            "max_tokens": max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

    with httpx.Client(timeout=timeout) as client:
        resp = client.post(url, headers=headers, json=payload)
        if resp.status_code >= 400:
            detail = resp.text[:300]
            raise ValueError(f"AI 接口返回 {resp.status_code}: {detail}")
        body = resp.json()
    return _extract_message_text(body, anthropic)


def grade_with_ai(question: Question, user_answer: str, settings: SystemSettings) -> AiGradeResult:
    api_key = (settings.ai_api_key or "").strip()
    if not api_key:
        raise ValueError("未配置 AI API Key，请先在系统设置中填写")

    base_url = settings.ai_api_base_url or "https://api.openai.com/v1"
    model = (settings.ai_model or "gpt-4o-mini").strip()
    content = _post_llm(
        base_url=base_url,
        api_key=api_key,
        model=model,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=_build_user_prompt(question, user_answer),
        max_tokens=1024,
        timeout=60.0,
        json_mode=not is_anthropic_api(base_url),
    )
    return _parse_ai_response(content)


def test_ai_connection(settings: SystemSettings) -> str:
    api_key = (settings.ai_api_key or "").strip()
    if not api_key:
        raise ValueError("请先填写 API Key")

    base_url = settings.ai_api_base_url or "https://api.openai.com/v1"
    model = (settings.ai_model or "gpt-4o-mini").strip()
    protocol = "Anthropic" if is_anthropic_api(base_url) else "OpenAI"
    _post_llm(
        base_url=base_url,
        api_key=api_key,
        model=model,
        system_prompt="你是一个测试助手。",
        user_prompt='请只回复 JSON：{"ok": true}',
        max_tokens=32,
        timeout=30.0,
        json_mode=not is_anthropic_api(base_url),
    )
    return f"连接成功（{protocol} 协议），模型 {model} 可用"

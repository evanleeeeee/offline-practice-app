import json
import re


def extract_plain_text(stored: str | None) -> str:
    if not stored:
        return ""
    try:
        doc = json.loads(stored)
        if doc.get("type") == "doc":
            return _walk_doc(doc).strip()
    except (json.JSONDecodeError, TypeError):
        pass
    return str(stored).strip()


def _walk_doc(node) -> str:
    if not isinstance(node, dict):
        return ""
    parts: list[str] = []
    node_type = node.get("type")
    if node_type == "text":
        parts.append(node.get("text") or "")
    elif node_type == "mathInline":
        parts.append(node.get("attrs", {}).get("latex") or "")
    elif node_type == "fillBlank":
        parts.append("____")
    elif node_type == "hardBreak":
        parts.append("\n")
    elif node_type == "codeBlock":
        code = "".join(_walk_doc(c) for c in node.get("content") or [])
        parts.append(code or "[代码]")
    for child in node.get("content") or []:
        parts.append(_walk_doc(child))
    return "".join(parts)


def format_fill_user_answer(user_raw: str) -> str:
    try:
        data = json.loads(user_raw)
    except json.JSONDecodeError:
        return user_raw.strip()
    if not isinstance(data, dict):
        return user_raw.strip()
    lines = []
    for blank_id, value in data.items():
        lines.append(f"{blank_id}: {str(value or '').strip()}")
    return "\n".join(lines) if lines else user_raw.strip()


def format_fill_reference_answer(answer_raw: str) -> str:
    try:
        data = json.loads(answer_raw)
    except json.JSONDecodeError:
        return answer_raw.strip()
    if data.get("type") != "fill":
        return answer_raw.strip()
    lines = []
    for blank in data.get("blanks") or []:
        label = blank.get("label") or f"填空{blank.get('index', '')}"
        ans = extract_plain_text(str(blank.get("answer") or ""))
        lines.append(f"{label}: {ans}")
    return "\n".join(lines) if lines else answer_raw.strip()


def normalize_base_url(url: str) -> str:
    return re.sub(r"/+$", "", (url or "").strip())

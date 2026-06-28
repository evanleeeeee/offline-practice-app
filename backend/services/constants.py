TYPE_MAP = {
    "单选": "single",
    "单选题": "single",
    "多选": "multiple",
    "多选题": "multiple",
    "判断": "judge",
    "判断题": "judge",
    "填空": "fill",
    "填空题": "fill",
    "简答": "short",
    "简答题": "short",
    "single": "single",
    "multiple": "multiple",
    "judge": "judge",
    "fill": "fill",
    "short": "short",
    "calc": "calc",
    "code": "code",
}

DIFFICULTY_MAP = {
    "1": 1,
    "2": 2,
    "3": 3,
    "简单": 1,
    "中等": 2,
    "困难": 3,
    "easy": 1,
    "medium": 2,
    "hard": 3,
}

JUDGE_TRUE = {"对", "正确", "true", "t", "yes", "y", "1", "√"}
JUDGE_FALSE = {"错", "错误", "false", "f", "no", "n", "0", "×"}


def normalize_type(raw: str) -> str | None:
    if not raw:
        return None
    return TYPE_MAP.get(raw.strip().lower()) or TYPE_MAP.get(raw.strip())


def normalize_difficulty(raw: str | int | None) -> int:
    if raw is None or str(raw).strip() == "":
        return 2
    key = str(raw).strip().lower()
    return DIFFICULTY_MAP.get(key, 2)


def normalize_judge_answer(raw: str) -> str | None:
    val = raw.strip().lower()
    if val in JUDGE_TRUE or raw.strip() in JUDGE_TRUE:
        return "对"
    if val in JUDGE_FALSE or raw.strip() in JUDGE_FALSE:
        return "错"
    return None

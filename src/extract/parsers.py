import re


def money_to_int_vnd(text: str | None) -> int | None:
    if not text:
        return None
    digits = re.sub(r"[^\d]", "", text)
    if not digits:
        return None
    val = int(digits)
    # guardrail: price in VND for mouse usually <= 200M
    if val <= 0 or val > 200_000_000:
        return None
    return val


def pct_to_float(text: str | None) -> float | None:
    if not text:
        return None
    # accept "-14%" or "14%" or "-14"
    m = re.search(r"(-?\d+(\.\d+)?)", text.replace(",", "."))
    if not m:
        return None
    return abs(float(m.group(1)))

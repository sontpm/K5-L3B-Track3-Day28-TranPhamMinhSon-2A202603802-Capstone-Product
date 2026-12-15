"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    candidates: list[tuple[int, str, float, str]] = []
    for m in _WRITTEN.finditer(transcript):
        candidates.append((m.start(), f"DH-{m.group(2)}", 0.95, m.group(0)))

    low = transcript.lower()
    for m_dh in re.finditer(r"đê hát", low):
        tail = low[m_dh.end():]
        digits: list[str] = []
        last_end = 0
        for tok_m in re.finditer(r"[^\s,.!?]+", tail):
            tok = tok_m.group(0)
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                last_end = tok_m.end()
            elif tok in FILLERS:
                last_end = tok_m.end()
                continue
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:
            span = transcript[m_dh.start():m_dh.end() + last_end]
            candidates.append((m_dh.start(), "DH-" + "".join(digits), 0.8, span))

    if candidates:
        _, order_id, confidence, evidence = max(candidates, key=lambda c: c[0])
        return {"order_id": order_id, "confidence": confidence, "evidence": evidence, "ask_back": False}
    return {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}

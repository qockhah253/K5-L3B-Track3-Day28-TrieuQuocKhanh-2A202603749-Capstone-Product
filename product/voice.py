"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}   # từ đệm hay gặp: "à", "thì", "số"...
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates: list[tuple[int, str, float, str]] = []

    for m in _WRITTEN.finditer(transcript):
        candidates.append((m.start(), f"DH-{m.group(2)}", 0.95, m.group(0)))

    low = transcript.lower()
    for m_dh in re.finditer(r"đê hát", low):
        pos = m_dh.start()
        tail_start = m_dh.end()
        digits: list[str] = []
        end_pos = tail_start
        for tok_m in re.finditer(r"[^\s,.!?]+", low[tail_start:]):
            tok = tok_m.group(0)
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end_pos = tail_start + tok_m.end()
            elif tok in FILLERS:
                end_pos = tail_start + tok_m.end()
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:
            candidates.append((pos, "DH-" + "".join(digits), 0.8, transcript[pos:end_pos]))

    if candidates:
        _, oid, conf, ev = max(candidates, key=lambda x: x[0])
        out.update(order_id=oid, confidence=conf, evidence=ev, ask_back=False)
    return out

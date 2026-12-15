"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# "không" KHÔNG phải từ đệm ở đây: trong mã đơn đọc bằng lời nó là số 0 ("đê hát hai không bảy").
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?]+")


def _spoken_candidates(transcript: str) -> list[tuple[int, str, str]]:
    """Mỗi lần nói "đê hát" + đúng 3 chữ số -> (vị trí, mã, đoạn làm bằng chứng). Đọc dở (< 3 số) thì bỏ."""
    out = []
    for m in _SPOKEN.finditer(transcript):
        digits: list[str] = []
        end = m.end()
        for tok in _TOKEN.finditer(transcript, m.end()):
            word = tok.group(0).lower()
            if word in WORD2DIGIT:             # xét chữ số TRƯỚC từ đệm
                digits.append(WORD2DIGIT[word])
                end = tok.end()
                if len(digits) == 3:
                    break
            elif word in FILLERS:
                continue
            else:
                break
        if len(digits) == 3:
            out.append((m.start(), "DH-" + "".join(digits), transcript[m.start():end]))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách có thể tự sửa trong cùng câu ("DH-859, à không phải, là dh 627"): lấy mã nói SAU CÙNG.
    Không đủ 3 chữ số thì không đoán, trả ask_back.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    cands = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    cands += [(pos, oid, ev, 0.8) for pos, oid, ev in _spoken_candidates(transcript)]
    if cands:
        _, oid, ev, conf = max(cands, key=lambda c: c[0])
        out.update(order_id=oid, confidence=conf, evidence=ev, ask_back=False)
    return out

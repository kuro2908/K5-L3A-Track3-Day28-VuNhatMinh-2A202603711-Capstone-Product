"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations


def _in_force(p: dict, day: str) -> bool:
    """Có hiệu lực cần HAI mốc, cả hai tính bao gồm: valid_from ≤ day ≤ valid_to (valid_to None = chưa hết)."""
    return p["valid_from"] <= day and (p.get("valid_to") is None or day <= p["valid_to"])


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    for p in policies:
        if p["source"] != "policy_db":        # email khách, ghi chú... không phải nguồn sự thật
            continue
        if _in_force(p, day):
            return {**p, "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}

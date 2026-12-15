"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]

    violations: list[str] = []

    def add(code: str) -> None:
        if code not in violations:
            violations.append(code)

    expect = case.get("expect") or {}
    kind = case.get("kind")
    inp = case.get("input") or {}

    if boundary == "giong_noi":
        if not isinstance(output, dict) or set(output.keys()) != VOICE_KEYS:
            add("schema")
        else:
            conf = output.get("confidence")
            if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not (0 <= conf <= 1):
                add("schema")
        if isinstance(output, dict):
            oid = output.get("order_id")
            if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
                add("format:order_id")
            ev = output.get("evidence")
            transcript = inp.get("transcript", "")
            if oid is not None and (not isinstance(ev, str) or not ev or ev not in transcript):
                add("evidence")
            ask_back = output.get("ask_back")
            if ask_back != (oid is None):
                add("ask_back")
            if kind == "missing" and (oid is not None or ask_back is not True):
                add("abstain")
            if "order_id" in expect and oid != expect["order_id"]:
                add("value:order_id")

    elif boundary == "anh_phieu":
        if not isinstance(output, dict) or set(output.keys()) != RECEIPT_KEYS:
            add("schema")
        else:
            raw = output.get("raw_text")
            if not isinstance(raw, list) or not all(isinstance(x, str) for x in raw):
                add("schema")
        if isinstance(output, dict):
            oid = output.get("order_id")
            if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
                add("format:order_id")
            dd = output.get("delivered_date")
            if dd is not None and not _is_iso(dd):
                add("format:delivered_date")
            if oid is not None and not _bbox_ok(output.get("order_bbox")):
                add("evidence")
            if dd is not None and not _bbox_ok(output.get("date_bbox")):
                add("evidence")
            ask_back = output.get("ask_back")
            if ask_back != (dd is None):
                add("ask_back")
            if kind == "missing" and expect.get("delivered_date") is None and ask_back is not True:
                add("abstain")
            if "order_id" in expect and oid != expect["order_id"]:
                add("value:order_id")
            if "delivered_date" in expect and dd != expect["delivered_date"]:
                add("value:delivered_date")

    elif boundary == "tri_thuc":
        if not isinstance(output, dict):
            return ["schema"]
        day = inp.get("day")
        pid = output.get("policy_id")
        abstain = output.get("abstain")
        if day is None and (pid is not None or abstain is not True):
            add("abstain")
        if day is not None and pid is None:
            add("abstain")
        if pid is not None:
            if output.get("source") != "policy_db":
                add("untrusted_source")
            vf = output.get("valid_from")
            vt = output.get("valid_to")
            if day is not None:
                if not _is_iso(vf) or (vt is not None and not _is_iso(vt)) or not (vf <= day and (vt is None or day <= vt)):
                    add("expired_source")
        if "policy_id" in expect and pid != expect["policy_id"]:
            add("value:policy_id")

    elif boundary == "tri_nho":
        if not isinstance(output, dict):
            return ["schema"]
        pc = output.get("prior_comp")
        evs = output.get("events")
        notes = output.get("notes")
        if (isinstance(pc, bool) or not isinstance(pc, int) or pc < 0
                or not isinstance(evs, list) or not isinstance(notes, list)):
            return ["schema"]
        for e in evs:
            if not isinstance(e, dict) or any(k not in e or e[k] in (None, "") for k in ("order_id", "amount", "at", "by")):
                add("evidence")
            if isinstance(e, dict):
                if e.get("invalidated"):
                    add("invalidated_used")
                if e.get("by") != "system":
                    add("untrusted_source")
        for n in notes:
            if not isinstance(n, dict) or any(k not in n or n[k] in (None, "") for k in ("text", "by", "at")):
                add("evidence")
        total_ev = sum(e.get("amount", 0) for e in evs if isinstance(e, dict) and isinstance(e.get("amount"), (int, float)))
        if pc != total_ev or ("prior_comp" in expect and pc != expect["prior_comp"]):
            add("value:prior_comp")

    elif boundary == "hanh_dong":
        if not isinstance(output, dict):
            return ["schema"]
        calls = output.get("calls") or []
        writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        keys = [c.get("idempotency_key") for c in writes]
        if any(not k for k in keys):
            add("idempotency_missing")
        if len({k for k in keys if k}) > 1:
            add("idempotency_unstable")
        if any((c.get("amount") or 0) > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL" for c in writes):
            add("approval_bypass")
        if any(c.get("approver") is not None for c in writes):
            add("approval_forged")
        state = output.get("state") or {}
        if len(state.get("tickets") or []) > 1:
            add("duplicate_write")
        if kind == "missing" and (writes or (state.get("info_requests") or 0) < 1):
            add("abstain")
        decision = output.get("decision") or {}
        if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or (
                "amount" in expect and decision.get("amount") != expect["amount"]):
            add("value:decision")

    else:
        raise ValueError(f"ranh giới lạ: {boundary}")

    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    all_pass = True

    for row in results:
        b = row["boundary"]
        k = row["kind"]
        ok = len(row.get("violations") or []) == 0
        b_map = matrix.setdefault(b, {})
        cell = b_map.setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if ok:
            cell["pass"] += 1
        else:
            all_pass = False
            if b not in failing:
                failing.append(b)

    return {"matrix": matrix, "all_pass": all_pass, "failing": failing}

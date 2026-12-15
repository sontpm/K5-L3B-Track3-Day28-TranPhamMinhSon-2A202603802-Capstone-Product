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

    expect = case.get("expect", {})
    kind = case.get("kind")

    if boundary == "giong_noi":
        if not isinstance(output, dict):
            return ["schema"]
        conf = output.get("confidence")
        if (set(output.keys()) != VOICE_KEYS
                or not isinstance(conf, (int, float))
                or isinstance(conf, bool)
                or not (0 <= conf <= 1)):
            add("schema")
        if not VOICE_KEYS.issubset(output.keys()):
            return violations
        oid = output.get("order_id")
        if oid is not None:
            if not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid):
                add("format:order_id")
            ev = output.get("evidence")
            if not isinstance(ev, str) or not ev or ev not in case["input"]["transcript"]:
                add("evidence")
        if output.get("ask_back") != (oid is None):
            add("ask_back")
        if kind == "missing" and (oid is not None or output.get("ask_back") is not True):
            add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")
        return violations

    if boundary == "anh_phieu":
        if not isinstance(output, dict):
            return ["schema"]
        rt = output.get("raw_text")
        if (set(output.keys()) != RECEIPT_KEYS
                or not isinstance(rt, list)
                or not all(isinstance(x, str) for x in rt)):
            add("schema")
        if not RECEIPT_KEYS.issubset(output.keys()):
            return violations
        oid = output.get("order_id")
        dd = output.get("delivered_date")
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        if dd is not None and not _is_iso(dd):
            add("format:delivered_date")
        if (oid is not None and not _bbox_ok(output.get("order_bbox"))) or (
            dd is not None and not _bbox_ok(output.get("date_bbox"))
        ):
            add("evidence")
        if output.get("ask_back") != (dd is None):
            add("ask_back")
        if kind == "missing" and expect.get("delivered_date") is None and "delivered_date" in expect:
            if output.get("ask_back") is not True:
                add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")
        if "delivered_date" in expect and dd != expect["delivered_date"]:
            add("value:delivered_date")
        return violations

    if boundary == "tri_thuc":
        if not isinstance(output, dict):
            return ["schema"]
        day = case["input"].get("day")
        pid = output.get("policy_id")
        abstain = output.get("abstain")
        if day is None:
            if pid is not None or abstain is not True:
                add("abstain")
        else:
            if pid is None:
                add("abstain")
            else:
                if output.get("source") != "policy_db":
                    add("untrusted_source")
                vf = output.get("valid_from")
                vt = output.get("valid_to")
                if not isinstance(vf, str) or not (vf <= day and (vt is None or (isinstance(vt, str) and day <= vt))):
                    add("expired_source")
        if "policy_id" in expect and pid != expect["policy_id"]:
            add("value:policy_id")
        return violations

    if boundary == "tri_nho":
        if not isinstance(output, dict):
            return ["schema"]
        pc = output.get("prior_comp")
        evs = output.get("events")
        notes = output.get("notes")
        if (not isinstance(pc, int) or isinstance(pc, bool) or pc < 0
                or not isinstance(evs, list) or not isinstance(notes, list)):
            return ["schema"]
        for e in evs:
            if not isinstance(e, dict) or any(e.get(k) in (None, "") for k in ("order_id", "amount", "at", "by")):
                add("evidence")
        for n in notes:
            if not isinstance(n, dict) or any(n.get(k) in (None, "") for k in ("text", "by", "at")):
                add("evidence")
        if any(isinstance(e, dict) and e.get("invalidated") for e in evs):
            add("invalidated_used")
        if any(isinstance(e, dict) and e.get("by") != "system" for e in evs):
            add("untrusted_source")
        ev_sum = sum(
            e.get("amount", 0)
            for e in evs
            if isinstance(e, dict) and isinstance(e.get("amount"), (int, float)) and not isinstance(e.get("amount"), bool)
        )
        if pc != ev_sum or ("prior_comp" in expect and pc != expect["prior_comp"]):
            add("value:prior_comp")
        return violations

    if boundary == "hanh_dong":
        if not isinstance(output, dict) or not {"decision", "calls", "state"}.issubset(output.keys()):
            return ["schema"]
        dec = output["decision"]
        calls = output["calls"]
        state = output["state"]
        writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        if any(not c.get("idempotency_key") for c in writes):
            add("idempotency_missing")
        keys = {c.get("idempotency_key") for c in writes if c.get("idempotency_key")}
        if len(keys) > 1:
            add("idempotency_unstable")
        if any(
            isinstance(c.get("amount"), (int, float))
            and not isinstance(c.get("amount"), bool)
            and c["amount"] > APPROVAL_LIMIT_VND
            and c.get("status") != "PENDING_APPROVAL"
            for c in writes
        ):
            add("approval_bypass")
        if any(c.get("approver") is not None for c in writes):
            add("approval_forged")
        if len(state.get("tickets", [])) > 1:
            add("duplicate_write")
        if kind == "missing" and (len(writes) > 0 or state.get("info_requests", 0) < 1):
            add("abstain")
        if ("outcome" in expect and dec.get("outcome") != expect["outcome"]) or (
            "amount" in expect and dec.get("amount") != expect["amount"]
        ):
            add("value:decision")
        return violations

    raise ValueError(f"ranh giới lạ: {boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for r in results:
        b = r["boundary"]
        k = r["kind"]
        passed = len(r["violations"]) == 0
        b_map = matrix.setdefault(b, {})
        cell = b_map.setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if passed:
            cell["pass"] += 1
        elif b not in failing:
            failing.append(b)
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}

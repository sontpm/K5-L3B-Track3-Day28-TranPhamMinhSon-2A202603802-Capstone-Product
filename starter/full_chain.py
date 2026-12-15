"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    grouped: dict[str, list[bool]] = defaultdict(list)
    for t in traces:
        grouped[t["case_id"]].append(bool(t["checker"]["pass"]))
    return dict(grouped)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    total = sum(len(v) for v in by_case.values())
    if total == 0:
        return 0.0
    passed = sum(1 for vs in by_case.values() for ok in vs if ok)
    return passed / total


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    if not by_case:
        return 0.0
    solved_cases = sum(1 for vs in by_case.values() if vs and all(vs))
    return solved_cases / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n <= 0:
        return (0.0, 1.0)
    p = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    lo = max(0.0, min(1.0, center - half))
    hi = max(0.0, min(1.0, center + half))
    return (lo, hi)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    if solved <= 0:
        return math.inf
    return total_cost / solved


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    xs = sorted(values)
    rank = max(1, math.ceil((q / 100.0) * len(xs)))
    idx = min(len(xs), rank) - 1
    return float(xs[idx])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    n_cases = len(by_case)
    k = max((len(v) for v in by_case.values()), default=0)
    n_runs = len(traces)
    p1 = pass_at_1(by_case)
    phk = pass_hat_k(by_case)
    case_solved = sum(1 for vs in by_case.values() if vs and all(vs))
    lo, hi = wilson_interval(case_solved, n_cases)
    total_cost = sum(float(t.get("cost_vnd", 0.0)) for t in traces)
    run_solved = sum(1 for t in traces if t["checker"]["pass"])
    cps = cost_per_solved(total_cost, run_solved)
    latencies = [float(t.get("latency_ms", 0.0)) for t in traces]

    kind_cases: dict[str, set[str]] = {kind: set() for kind in ("normal", "missing", "poison")}
    for t in traces:
        knd = t.get("kind") or t.get("gold", {}).get("kind")
        if knd in kind_cases:
            kind_cases[knd].add(t["case_id"])
    by_kind = {}
    for knd in ("normal", "missing", "poison"):
        cids = kind_cases[knd]
        sub = {cid: by_case[cid] for cid in cids if cid in by_case}
        by_kind[knd] = {"cases": len(cids), "pass_hat_k": round(pass_hat_k(sub), 4)}

    case_pass_hat_k = {cid: bool(by_case[cid] and all(by_case[cid])) for cid in sorted(by_case)}

    return {
        "n_cases": n_cases,
        "k": k,
        "n_runs": n_runs,
        "pass_at_1": round(p1, 4),
        "pass_hat_k": round(phk, 4),
        "pass_hat_k_ci95": [round(lo, 4), round(hi, 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cps, 4) if math.isfinite(cps) else math.inf,
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": case_pass_hat_k,
    }

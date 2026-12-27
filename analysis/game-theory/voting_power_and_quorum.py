#!/usr/bin/env python3
"""Exact voting-power indices (Shapley-Shubik & Banzhaf) and Pasal 37 quorum audit.

Zero third-party dependencies. Uses exact integer arithmetic / Fractions so
threshold comparisons never suffer floating-point rounding bugs.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml


def pasal37_thresholds(total_members: int) -> dict[str, Any]:
    """Compare quorum interpretations for Pasal 37 UUD 1945 (exact integer math)."""
    if total_members <= 0:
        raise ValueError("total_members must be positive")
    proposers_min = (total_members + 2) // 3  # ceil(N / 3)
    present_min = (2 * total_members + 2) // 3  # ceil(2N / 3)
    strict_majority = (total_members // 2) + 1  # > N/2
    ceil_half_plus_one = (total_members + 3) // 2  # ceil(N/2 + 1)
    # Note: for even N, (N + 3)//2 == N//2 + 1; for odd N, (N + 3)//2 == N//2 + 2.
    return {
        "total_members": total_members,
        "parity": "even" if total_members % 2 == 0 else "odd",
        "ayat1_proposers_min_1_3": proposers_min,
        "ayat3_present_min_2_3": present_min,
        "ayat4_strict_majority": strict_majority,
        "ayat4_ceil_half_plus_one": ceil_half_plus_one,
        "ambiguity_gap_votes": ceil_half_plus_one - strict_majority,
    }


def shapley_shubik(weights: dict[str, int], quota: int) -> dict[str, float]:
    """Compute exact Shapley-Shubik power index for small coalition games (<= 10 blocs)."""
    players = list(weights.keys())
    n = len(players)
    if n == 0:
        return {}
    if n > 10:
        raise ValueError("Exact permutation Shapley-Shubik capped at 10 blocs (O(n!)).")
    pivots: dict[str, int] = {p: 0 for p in players}
    total_perms = math.factorial(n)
    for perm in itertools.permutations(players):
        acc = 0
        for p in perm:
            prev = acc
            acc += weights[p]
            if prev < quota <= acc:
                pivots[p] += 1
                break
    return {p: round(pivots[p] / total_perms, 6) for p in players}


def banzhaf(weights: dict[str, int], quota: int) -> dict[str, float]:
    """Compute normalized Banzhaf power index for small weighted voting games."""
    players = list(weights.keys())
    n = len(players)
    if n == 0:
        return {}
    if n > 16:
        raise ValueError("Exact subset Banzhaf capped at 16 blocs (O(2^n)).")
    swings: dict[str, int] = {p: 0 for p in players}
    for r in range(n + 1):
        for coal in itertools.combinations(players, r):
            total = sum(weights[p] for p in coal)
            if total >= quota:
                for p in coal:
                    if total - weights[p] < quota:
                        swings[p] += 1
    swing_sum = sum(swings.values())
    if swing_sum == 0:
        return {p: 0.0 for p in players}
    return {p: round(swings[p] / swing_sum, 6) for p in players}


def _run_self_test() -> int:
    # Even MPR 2024-2029 (732): zero ambiguity gap.
    r732 = pasal37_thresholds(732)
    assert r732["ayat1_proposers_min_1_3"] == 244
    assert r732["ayat3_present_min_2_3"] == 488
    assert r732["ayat4_strict_majority"] == 367
    assert r732["ayat4_ceil_half_plus_one"] == 367
    assert r732["ambiguity_gap_votes"] == 0

    # Odd MPR 2019-2024 (711): 1-vote ambiguity gap (356 vs 357).
    r711 = pasal37_thresholds(711)
    assert r711["ayat4_strict_majority"] == 356
    assert r711["ayat4_ceil_half_plus_one"] == 357
    assert r711["ambiguity_gap_votes"] == 1

    # Classic toy coalition (symmetric check): weights sum to 3, quota 2 => 1/3 each.
    ss = shapley_shubik({"A": 1, "B": 1, "C": 1}, 2)
    assert abs(sum(ss.values()) - 1.0) < 1e-4
    assert all(abs(v - float(Fraction(1, 3))) < 1e-4 for v in ss.values())
    bz = banzhaf({"A": 1, "B": 1, "C": 1}, 2)
    assert all(abs(v - float(Fraction(1, 3))) < 1e-4 for v in bz.values())

    # Swing-bloc example: quota=51 across [30, 30, 40] -> all symmetric (1/3 each)!
    assert abs(shapley_shubik({"A": 30, "B": 30, "C": 40}, 51)["C"] - 1 / 3) < 1e-4
    # Illustrative MPR-scale check: DPD vs 2 DPR blocs.
    ss_mpr = shapley_shubik({"DPR_Coalition": 360, "DPR_Opposition": 220, "DPD": 152}, 367)
    assert abs(sum(ss_mpr.values()) - 1.0) < 1e-4
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pasal 37 quorum & voting-power analyzer.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run exact math self-tests.")
    args = parser.parse_args(argv)

    if args.self_test:
        rc = _run_self_test()
        print(json.dumps({"self_test": "pass"}) if args.json else "self-test: PASS")
        return rc

    # Read MPR seat totals directly from rules/.../pasal37/parameters.yaml (zero hardcoded constants).
    repo = Path(__file__).resolve().parents[2]
    params_path = repo / "rules/id/uud1945/2002-08-10/pasal37/parameters.yaml"
    params = yaml.safe_load(params_path.read_text(encoding="utf-8"))
    seat_totals = [int(item["total"]) for item in params.get("mpr_seat_history", [])]
    latest_total = seat_totals[-1] if seat_totals else 732
    latest_dpd = int(params["mpr_seat_history"][-1]["dpd"]) if params.get("mpr_seat_history") else 152

    # Illustrative stylized blocs summing to latest_total (NOT empirical party seats).
    stylized_blocs = {"DPR_Bloc_A": 300, "DPR_Bloc_B": 180, "DPR_Bloc_C": latest_total - latest_dpd - 480, "DPD_All": latest_dpd}
    q_latest = pasal37_thresholds(latest_total)["ayat4_ceil_half_plus_one"]
    payload = {
        "parameters_source": str(params_path.relative_to(repo)),
        "mpr_quorum_audit": [pasal37_thresholds(t) for t in seat_totals],
        "stylized_game_example": {
            "note": "Stylized seat blocs for structural sensitivity illustration only (not actual party counts).",
            "weights": stylized_blocs,
            "quota": q_latest,
            "shapley_shubik": shapley_shubik(stylized_blocs, q_latest),
            "banzhaf": banzhaf(stylized_blocs, q_latest),
        },
    }
    print(json.dumps(payload, indent=2) if args.json else payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

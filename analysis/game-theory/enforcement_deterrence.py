#!/usr/bin/env python3
"""Becker deterrence & mechanism-design incentive-compatibility analyzer.

Evaluates whether a statutory sanction satisfies deterrence equilibrium:
    E[sanction] = p_detect * p_convict * effective_penalty >= violation_gain + compliance_cost_saving
and quantifies the minimum penalty multiplier needed when enforcement is weak.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class DeterrenceScenario:
    name: str
    violation_gain: float
    p_detect: float
    p_convict: float
    statutory_penalty: float
    enforcement_delay_years: float = 0.0
    annual_discount_rate: float = 0.05


def evaluate_deterrence(s: DeterrenceScenario) -> dict[str, Any]:
    if not (0.0 <= s.p_detect <= 1.0 and 0.0 <= s.p_convict <= 1.0):
        raise ValueError("Probabilities must be in [0, 1].")
    if s.violation_gain < 0 or s.statutory_penalty < 0:
        raise ValueError("Monetary values must be non-negative.")
    discount = (1.0 + s.annual_discount_rate) ** (-s.enforcement_delay_years)
    p_total = s.p_detect * s.p_convict
    expected_penalty = p_total * s.statutory_penalty * discount
    incentive_compatible = expected_penalty >= s.violation_gain
    min_penalty_needed = (
        round(s.violation_gain / (p_total * discount), 2) if (p_total * discount) > 0 else None
    )
    return {
        "scenario": asdict(s),
        "p_effective": round(p_total, 4),
        "delay_discount_factor": round(discount, 4),
        "expected_penalty": round(expected_penalty, 2),
        "deterrence_gap": round(expected_penalty - s.violation_gain, 2),
        "incentive_compatible": incentive_compatible,
        "min_statutory_penalty_for_ic": min_penalty_needed,
    }


def _run_self_test() -> int:
    # Weak detection (0.1) & low conviction (0.5) => p=0.05; fine=100 vs gain=50 => NOT deterred.
    weak = evaluate_deterrence(
        DeterrenceScenario("weak", violation_gain=50, p_detect=0.1, p_convict=0.5, statutory_penalty=100)
    )
    assert weak["incentive_compatible"] is False
    assert weak["expected_penalty"] == 5.0
    assert weak["min_statutory_penalty_for_ic"] == 1000.0

    # High automation / RaC detection (0.8) & swift enforcement (delay=0) => deterred.
    strong = evaluate_deterrence(
        DeterrenceScenario("rac_automated", violation_gain=50, p_detect=0.8, p_convict=0.8, statutory_penalty=100)
    )
    assert strong["incentive_compatible"] is True
    assert strong["expected_penalty"] == 64.0
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Becker expected-deterrence & IC calculator.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--self-test", action="store_true", help="Run self-tests.")
    args = parser.parse_args(argv)

    if args.self_test:
        rc = _run_self_test()
        print(json.dumps({"self_test": "pass"}) if args.json else "self-test: PASS")
        return rc

    scenarios = [
        DeterrenceScenario(
            name="illustrative_manual_audit_with_delay",
            violation_gain=100.0,
            p_detect=0.15,
            p_convict=0.50,
            statutory_penalty=500.0,
            enforcement_delay_years=2.0,
        ),
        DeterrenceScenario(
            name="illustrative_rac_realtime_gate",
            violation_gain=100.0,
            p_detect=0.80,
            p_convict=0.75,
            statutory_penalty=200.0,
            enforcement_delay_years=0.1,
        ),
    ]
    results = [evaluate_deterrence(s) for s in scenarios]
    payload = {
        "note": "Stylized unitless parameters illustrating leverage of detection probability & delay vs fine magnitude.",
        "results": results,
    }
    print(json.dumps(payload, indent=2) if args.json else payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

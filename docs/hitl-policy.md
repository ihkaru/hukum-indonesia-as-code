# Human-in-the-Loop (HITL) Governance Policy

Aligned with meaningful human oversight principles (EU AI Act Art. 14(4) anti-automation-bias norms, risk-tiered autonomy, and programmatic Separation of Duties).

## 1. Risk-Tiered Autonomy Matrix

| Plane / Change Scope | Oversight Tier | Required Gate | Minimum Reviewers |
| :--- | :--- | :--- | :--- |
| Formatting, read-only audits, math self-tests | **HOTL** (Out of loop) | Automated CI checks pass | 0 (auto-verifiable) |
| `analysis/` docs & stylized simulations | **HOOTL** (On the loop) | `--self-test` pass + async review + explicit `stylized` labeling | 1 reviewer |
| `proposals/` (new RFC / `what_if/`) | **Quarantine Gate** | Must stay `draft_proposal` (no `status: active`), RFC template complete | 1 reviewer |
| `rules/` (`review_status: draft` → `verified`) | **HITL Hard Gate** | CI pass + CFF checklist + independent human review (no self-approval) | 1 independent owner |
| `corpus/`, `jurisprudence/`, `*_test.rego`, governance files (`AGENTS.md`, `.github/`, `scripts/`) | **HITL Strict Gate** | Primary official source URL + CFF provisional judgment + SoD enforcement | 2 independent reviews (when team > 1; documented solo attestation otherwise) |

## 2. Cognitive Forcing Functions (CFF) Against Rubber-Stamping

Merely showing AI explanations can *increase* blind reliance. Every HITL review uses mandatory cognitive friction (see `.github/PULL_REQUEST_TEMPLATE/hitl-legal-review.md`):

1. **Provisional Judgment First:** Reviewer records their own reading of the official legal text *before* checking the AI-generated Rego or recommendation.
2. **Active Source Verification:** Verify the retrieved **full official file** (`source_url`, `retrieved_at`, `sha256`, `byte_size` per `docs/source-acquisition-policy.md`), exact citation, `valid_from`/`valid_to`, and clause-by-clause coverage. Reject promotions referencing `acquisition_status: pending_raw_file`.
3. **Boundary & Failure Check:** Inspect empty input (`{}`), wrong-type input, and even/odd `N` edge cases.
4. **Reconciliation Note:** Whenever human judgment differs from AI output, record the explicit override rationale in `audits/hitl_decisions.jsonl`.

## 3. Status Promotion Ladder

```text
draft (AI default) ──[Source verified + CFF]──> legal_reviewed ──[Tests + SoD sign-off]──> verified
```

No AI agent may self-promote an entry past `draft`.

## 4. Separation of Duties (SoD) & Governance Paradox Protection

- `author` must differ from `reviewer` on every entry in `audits/hitl_decisions.jsonl` (enforced deterministically by `analysis/governance/hitl_audit.py`).
- Governance files (`AGENTS.md`, `.github/CODEOWNERS`, `.github/workflows/`, `scripts/`, `analysis/governance/`) are protected under the same strict review tier as `rules/` and `corpus/`.

## 5. Automation-Bias Monitoring & Red-Teaming

- Track `override_or_reject_rate` in `audits/hitl_decisions.jsonl` via `hitl_audit.py`.
- Once >= 10 non-seeded decisions exist, an override/modify/reject rate below **5%** raises an `automation_bias_warning` prompting a manual sample audit.
- Periodically inject synthetic flawed review cases (`seeded_error: true`) to verify reviewers and CI continue catching errors.

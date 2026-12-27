# AGENTS.md — `hukum-indonesia-as-code`

Single source of truth for all AI agents and human maintainers. Keep this file portable and under 120 lines (no machine-local paths or credentials).

## Verification Commands (Run First)

```bash
python3 analysis/graph/roadmap_scheduler.py --next --json
python3 scripts/repo_audit.py --json
python3 analysis/graph/legal_graph_audit.py --json
python3 analysis/graph/roadmap_scheduler.py --audit --self-test --json
python3 analysis/governance/hitl_audit.py --self-test
python3 analysis/game-theory/voting_power_and_quorum.py --self-test
python3 analysis/game-theory/enforcement_deterrence.py --self-test
```

When `opa` and `regal` are installed:
```bash
opa check --strict rules/
opa test -v rules/
opa inspect -a rules/
```

## Architecture (5-Plane FRBR + Bitemporal Separation)

| Plane | Path | Role & Mutability |
| :--- | :--- | :--- |
| 1. Corpus | `corpus/` | Immutable FRBR `Work -> Expression (<lang>@YYYY-MM-DD) -> Manifestation`. Valid time lives in dirs/YAML; Git tracks transaction time. |
| 2. Jurisprudence | `jurisprudence/` | Judicial rulings (`mk/`, `ma/`) overlaying interpretation without mutating statutory text. |
| 3. Executable Rules | `rules/` | Fail-closed OPA/Rego 1.0 mirroring Expressions + separate `parameters.yaml` + `*_test.rego`. |
| 4. Analysis | `analysis/` | Systems thinking, game theory / deterrence math, graph/bitemporal & HITL auditors. |
| 5. Proposals | `proposals/` | **Quarantined** AI/human reform RFCs & `what_if/` models. Never declare `status: active`. |

## Three-Tier Boundaries

### Always
- Spend the majority of effort mapping `corpus/` → executable Rego code, tests, and quantitative analysis (not meta-documents).
- Always **push completed work to GitHub (`origin`) before requesting human review**, because the human reviewer reviews on GitHub.
- Follow the BFS-to-A* roadmap in `roadmap/README.md` (`roadmap/frontier.json` + sharded `roadmap/phases/<bucket>/`). Drain Layer 0 UUD 1945 BFS phases before opening A* statutory expansion.
- Acquire the **full official source file from the internet** (`source_url`, `retrieved_at`, `sha256`, `byte_size`) for every corpus entry — see `docs/source-acquisition-policy.md`.
- Cite provisions via stable AKN-inspired URIs (`/akn/id/...`), never brittle relative paths.
- Tag every Rego package `# METADATA` (`scope: package`) with `custom.norm_type` in `{enforceable, delegated, interpretive}` and ISO-8601 `custom.effective_from`.
- Make decision rules fail closed (`default <decision> := false`), validate input types/ranges, expose 3-valued status (`compliant` | `non_compliant` | `insufficient_evidence`), and use integer cross-multiplication with explicit `custom.rounding_policy`.
- Default every AI-authored artifact to `review_status: draft`.
- Label stylized analytical parameters explicitly as illustrative (never empirical legal fact).

### Ask First (HITL Hard Gate — See `docs/hitl-policy.md`)
- Adding, modifying, or promoting any file in `corpus/`, `jurisprudence/`, or `rules/` beyond `review_status: draft`.
- Changing governance/control files (`AGENTS.md`, `GEMINI.md`, `.github/CODEOWNERS`, `.github/workflows/`, `scripts/`, `*_test.rego`).
- Promoting an item out of `proposals/` or marking any status `legal_reviewed` / `verified`.
- Creating remote releases, pushing force updates, or deleting historical records.

### Never
- Never write or paraphrase statutory provisions from LLM memory without the retrieved full official file (if unavailable, mark `acquisition_status: pending_raw_file` and keep dependent rules `draft`).
- Never fabricate *Pasal*, Staatsblad numbers, *Putusan MK*, or treat unpassed amendments (e.g., Amandemen V discourse) as active law.
- Never let `interpretive` norms emit `allow`, `deny`, or `blocking`/`fatal` violations (emit `review_flags` only).
- Never self-approve your own PR/entry or weaken test assertions / `norm_type` just to pass checks.
- Never edit historical `corpus/` expressions in place to fit code or opinions.

## Conditional References
- Read `roadmap/README.md` before choosing, creating, or advancing any numbered phase.
- Read `docs/source-acquisition-policy.md` before adding or extracting any legal corpus/ruling.
- Read `docs/hitl-policy.md` before reviewing, approving, or promoting changes (Cognitive Forcing Functions, SoD, override-drift monitoring).
- Read `proposals/README.md` and `proposals/templates/reform-rfc-template.md` before drafting a reform recommendation.
- Read `audits/README.md` before recording an entry in `audits/hitl_decisions.jsonl`.

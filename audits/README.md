# HITL Decision Audit Ledger (`hitl_decisions.jsonl`)

Log *append-only* (JSON Lines) untuk mencatat keputusan tinjauan manusia atas perubahan berisiko tinggi pada `corpus/`, `jurisprudence/`, `rules/`, atau promosi `proposals/`.

## Skema Baris JSONL

```json
{
  "decision_id": "HITL-0001",
  "decided_at": "2026-12-28T10:00:00+07:00",
  "target_uri": "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_37",
  "plane": "rules",
  "author": "ai-agent",
  "reviewer": "ihkaru",
  "action": "approve",
  "provisional_judgment_recorded": true,
  "source_verified": true,
  "rationale": "Verified official text and integer boundary tests.",
  "seeded_error": false
}
```

Aturan yang diaudit otomatis oleh `analysis/governance/hitl_audit.py`:
- `author != reviewer` (Separation of Duties wajib).
- `action` harus dalam `{approve, modify, reject, override}`.
- Untuk `plane` dalam `{corpus, jurisprudence, rules}`, `provisional_judgment_recorded` dan `source_verified` wajib `true` pada aksi `approve`/`modify`.
- Peringatan *automation bias* bila >= 10 keputusan non-seeded memiliki rasio `modify|reject|override` < 5%.

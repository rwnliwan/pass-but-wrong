# PassButWrong — an evidence contract for OSPS-VM-01.01

A PASS is a claim, not proof. Compared and selected with agent assistance; published as applicant evidence on 16 December 2026. This small prototype asks, for one OpenSSF
Baseline control, what evidence is actually enough to support that claim.

**Control:** OSPS-VM-01.01 `DisclosurePolicy` — "Security policy includes
disclosure process" (level 2, depends on OSPS-VM-02.01 `HasSecurityPolicy`),
as implemented in Darnit's `darnit-baseline` package against the pinned
baseline `spec_version = "OSPS v2026.02.19"`
(`packages/darnit-baseline/src/darnit_baseline/openssf-baseline.toml`;
VM-01.01 `docs_url` → baseline.openssf.org/versions/2026-02-19). That
version's control text: "While active, the project documentation MUST
include a policy for coordinated vulnerability disclosure (CVD), with a
clear timeframe for response." Darnit's `llm_eval` prompt for the control
says the same from the checker's side: "A policy without any timeframe, or
one that states there is no process, MUST fail."

**Position relative to what Darnit already has.** This is not a new
mechanism proposed from outside. Darnit already tests exactly this failure
mode: `tests/darnit_baseline/test_weak_evidence.py` (feature 041 US1,
"weak evidence cannot produce a PASS") audits placeholder documents and
asserts no content control — OSPS-VM-01.01 included — concludes PASS from
a presence or keyword step, and
`tests/darnit_baseline/corpus/known_false_pass.toml` gates the adversarial
corpus so any false PASS fails CI, with a tolerated-exceptions list that
can only shrink and is currently empty. Today that evidence contract lives
implicitly in per-control handler ordering and in the corpus. This
prototype states it explicitly as data (evidence class → verdict ceiling)
for one control and proposes adding its fixtures to the existing corpus,
as an addition to feature 041's tests rather than a replacement idea.

## What's here

- `EVIDENCE-CONTRACT.md` — the contract: evidence class → allowed verdict
  (satisfied / not satisfied / undecidable), with reasons.
- `evidence_contract.py` — the contract as executable code.
- `tests/test_evidence_contract.py` — 8 pytest cases, each naming its
  evidence class and expected verdict. Four cases end undecidable on
  purpose: routing to a human is a passing outcome, not an error. No path
  lets a signed attestation alone produce "satisfied".
- `DESIGN-PROPOSAL.md` — one-page proposal for stating the evidence
  contract feature 041 already enforces as explicit data, with fixtures
  added to the existing corpus. It now includes a case-by-case comparison
  of the eight prototype fixtures against `test_weak_evidence.py` and
  `known_false_pass.toml` as read on 16 Dec 2026, and names the one case
  to add first: signed attestation alone, a class feature 041's audit
  helper switches off (`evaluate_claims=False`) rather than exercises.

Run the tests:

```bash
python -m pytest tests/ -v
```

## Honest limits

- **Separate prototype.** This was written after reading Darnit's README,
  package structure, and `openssf-baseline.toml` control definitions
  read-only on GitHub (16 Dec 2026). Darnit's code was not cloned or run,
  and this prototype has not been executed inside Darnit.
- **Synthetic fixtures.** Every test case is invented and labelled. Nothing
  here audits a real repository.
- **No claim about Darnit.** This work does not claim Darnit has ever given
  a wrong PASS, on this control or any other. It states a contract for
  what evidence may claim, using Darnit's own stated requirements for this
  control (channel, process, concrete timeframe) as the bar. The
  `pattern` handler's regexes for VM-01.01 —
  `(disclos|report|contact)` and `(process|procedure|timeline)`, no
  timeframe term — are cited only to show why the boundary is worth
  declaring; `test_weak_evidence.py` shows the keyword-only PASS path for
  placeholders is already closed, so the regex is not evidence of an open
  hole.
- **Documentation ≠ practice.** Even satisfied evidence proves a documented
  policy, not that disclosure works well in reality. That judgement stays
  with people — which is why undecidable exists.

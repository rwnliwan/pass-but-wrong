# Design Proposal — Evidence Contracts for Baseline Controls

*One-page proposal in the spirit of the Darnit mentorship's week 3–4 design
proposal. Worked example: OSPS-VM-01.01 `DisclosurePolicy`.*

## Problem

A compliance checker can be wrong in two directions. A false fail is noisy
and self-reporting: a human shows up. A false pass is silent: the finding
never surfaces, because passing looks like nothing. The usual source is not
a broken check but a category error — evidence that proves existence,
attribution, or a platform setting is treated as evidence of content.

Darnit already guards this failure mode, and this proposal builds on that
work rather than introducing the idea. Feature 041 added
`tests/darnit_baseline/test_weak_evidence.py` — "weak evidence cannot
produce a PASS" — which audits placeholder documents and asserts that no
content control, OSPS-VM-01.01 included, concludes PASS from a presence or
keyword step. The adversarial corpus gate in
`tests/darnit_baseline/corpus/known_false_pass.toml` fails CI on any false
PASS by a step allowed to conclude PASS; its tolerated-exceptions list can
only shrink and is currently empty.

So the evidence contract already exists in Darnit — but it lives
implicitly, spread across per-control handler ordering in
`openssf-baseline.toml` and across corpus fixtures. What is not yet
explicit is the contract as data: for each control, which evidence classes
may produce which verdict, stated once where a plugin author can read and
reuse it instead of re-deriving it from handler order. The worked example
is OSPS-VM-01.01 against the pinned `spec_version = "OSPS v2026.02.19"`,
whose control text requires a CVD policy "with a clear timeframe for
response" and whose `llm_eval` prompt states: "A policy without any
timeframe, or one that states there is no process, MUST fail."

## Proposal

Add a small, declarative **evidence contract** per control, alongside the
existing handlers:

- Evidence is typed by class: file existence, file content, signed
  attestation, command/platform output.
- Each class has a maximum verdict it may support on its own. Content can
  satisfy a documentation control; existence, signature, and settings
  cannot — they cap at *undecidable*.
- Verdicts are three-valued: satisfied, not satisfied, undecidable.
  Undecidable is Darnit's existing WARN — `ARCHITECTURE.md`:
  "WARN means 'we don't know' and is treated the same as FAIL for
  compliance calculations" — with one treatment difference: it feeds the
  human/manual path Darnit already has as a named queue entry, instead of
  only counting as a fail. It is a first-class result, not an error state
  and not a new verdict.
- Contradictory evidence (satisfying text, contradicting attestation or
  platform setting) always downgrades to undecidable.

`EVIDENCE-CONTRACT.md` and `evidence_contract.py` in this folder are the
worked example for OSPS-VM-01.01, with 8 pytest cases covering sufficient,
insufficient, placeholder, existence-only, attestation-only,
command-output-only, conflicting, and confirmed-absence evidence.

## Integration path

1. Express the contract in the control TOML as data (evidence class →
   verdict ceiling), so plugins inherit the same discipline without code.
2. Map existing handler results onto evidence classes: pattern and
   `llm_eval` read content; locators prove existence; attestations prove
   attribution. The contract then bounds what their combination may claim.
3. Surface undecidable in reports as "needs a person", with the reason
   string naming the missing or conflicting evidence class — the same
   disposition discipline as fraud/AML screening queues.
4. Add fixtures to the corpus that already exists: the eight labelled
   cases here (sufficient, insufficient, placeholder, existence-only,
   attestation-only, command-output-only, conflicting, confirmed-absence)
   become corpus fixtures alongside `test_weak_evidence.py`, gated by
   `known_false_pass.toml` like every other false-PASS case, so contract
   changes are regression-tested by the mechanism feature 041 built.

## What this adds to feature 041, case by case

Scope of this comparison, stated plainly: the two upstream files read
read-only on 16 Dec 2026 — `tests/darnit_baseline/test_weak_evidence.py`
and `tests/darnit_baseline/corpus/known_false_pass.toml` (the corpus gate;
its tolerated-exceptions list is currently empty). This is not a claim
about Darnit's whole test suite; coverage may exist elsewhere that this
comparison does not see.

What feature 041 already asserts, by test name:

- `test_placeholder_documents_do_not_pass` audits a scratch repo whose
  documents are placeholders — including a `SECURITY.md` stating "This
  project has no security policy… Do not report vulnerabilities." — and
  asserts none of the nine `CONTENT_CONTROLS`, OSPS-VM-01.01 included,
  concludes PASS. It runs with `gh` shimmed offline, `stop_on_llm=True`,
  and `evaluate_claims=False`.
- `test_missing_documents_still_fail` audits an empty repo and asserts
  FAIL concluded by `file_exists` for OSPS-DO-01.01, OSPS-VM-02.01,
  OSPS-GV-01.01, and OSPS-GV-03.01. OSPS-VM-01.01 is not in that list.

The eight prototype fixtures against that coverage:

| Prototype fixture (expected verdict) | Covered by feature 041 as read? |
|---|---|
| `test_file_content_placeholder_is_not_satisfied` (not satisfied) | Yes, in substance: `test_placeholder_documents_do_not_pass` already asserts placeholder/no-policy documents cannot PASS VM-01.01. The prototype only labels the expected verdict more precisely. |
| `test_confirmed_absence_is_not_satisfied` (not satisfied) | Partly: `test_missing_documents_still_fail` covers missing documents, but its FAIL assertions name four controls and VM-01.01 is not one of them. |
| `test_file_content_without_timeframe_is_not_satisfied` (not satisfied) | Adjacent, not the same case: the upstream placeholder states there is no process at all; a channel-plus-process policy missing only the timeframe is not isolated. |
| `test_file_existence_alone_is_undecidable` (undecidable) | Adjacent: upstream asserts existence/keyword steps cannot conclude PASS, but does not isolate "file located, content never read" or name its expected verdict. |
| `test_file_content_complete_policy_is_satisfied` (satisfied) | Not in these files: both upstream tests are negative cases; no positive-content fixture pins what sufficient evidence looks like. |
| `test_signed_attestation_alone_is_undecidable` (undecidable) | Not in these files: the audit helper runs with `evaluate_claims=False`, so the attestation/claims evidence class is switched off, not exercised. |
| `test_command_output_alone_is_undecidable` (undecidable) | Not in these files: `gh` is shimmed to fail offline, so platform-setting evidence (e.g. private reporting enabled) is absent rather than tested as insufficient. |
| `test_conflicting_attestation_and_content_is_undecidable` (undecidable) | Not in these files: no fixture combines satisfying content with a contradicting attestation. |

**The one case I would add first:
`test_signed_attestation_alone_is_undecidable`.** Feature 041's own audit
helper disables claim evaluation, so within the weak-evidence suite the
attestation class — the evidence type most likely to be mistaken for
content, because a signature feels like verification — has no fixture
asserting its verdict ceiling. The contribution is one corpus fixture:
a signed attestation claiming a disclosure policy exists, no policy text,
expected outcome not PASS (WARN/undecidable in the contract's terms),
gated by `known_false_pass.toml` like every other false-PASS case. This
is a coverage addition to feature 041, not a claim that Darnit currently
passes such a case; if equivalent coverage exists outside the two files
compared here, the fallback contribution is the table itself — evidence
class → when it is enough for PASS, FAIL, or WARN — stated as data next
to the control, which is the proposal above.

## Limits

This prototype is separate from Darnit: it was written after reading
Darnit's README, package layout, and the `openssf-baseline.toml` control
definitions, but it has not been run inside Darnit, and it makes no claim
that Darnit currently passes or fails any of these cases. Fixtures are
synthetic. The contract governs what evidence may claim, not whether a
project's real disclosure practice is good — that remains a human judgement
the undecidable queue exists to protect.

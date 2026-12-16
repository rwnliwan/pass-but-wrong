# Evidence Contract — OSPS-VM-01.01 DisclosurePolicy

**Control:** OSPS-VM-01.01 `DisclosurePolicy` (OpenSSF Baseline, level 2,
vulnerability management): "Security policy includes disclosure process."
It depends on OSPS-VM-02.01 `HasSecurityPolicy`.

**Pinned baseline version.** Darnit's control definitions
(`packages/darnit-baseline/src/darnit_baseline/openssf-baseline.toml`, read
16 Dec 2026) declare `spec_version = "OSPS v2026.02.19"`, and the
VM-01.01 block's `docs_url` points to
`https://baseline.openssf.org/versions/2026-02-19#osps-vm-0101`. The
control text in that pinned version reads: "While active, the project
documentation MUST include a policy for coordinated vulnerability disclosure
(CVD), with a clear timeframe for response." The timeframe requirement
below therefore stands against the pinned version, not against a later
Baseline release.

In that TOML the control locates `SECURITY.md` (root, `.github/`, or
`docs/`) and passes via a `pattern` handler, an `llm_eval` handler, or
manual steps. The `llm_eval` handler's prompt for VM-01.01 states the bar
explicitly: "A policy without any timeframe, or one that states there is
no process, MUST fail."
(`packages/darnit-baseline/src/darnit_baseline/openssf-baseline.toml`,
`[[controls."OSPS-VM-01.01".passes]]`, `handler = "llm_eval"`.)

One technical fact, stated carefully: the `pattern` handler for VM-01.01
is only two regexes, `(disclos|report|contact)` and
`(process|procedure|timeline)`, with no timeframe term; the timeframe
requirement lives in the `llm_eval` prompt, in `help_md`, and in the
remediation steps. This is not an open hole and is not presented as one:
Darnit's `tests/darnit_baseline/test_weak_evidence.py` (feature 041)
already shows the keyword-only PASS path for placeholder documents is
closed for this control. The regex is cited only as the reason the
evidence-class boundary is worth stating explicitly as data, not as
evidence that Darnit still passes weak policies.

**Question this contract answers:** what evidence is enough to say the
control is satisfied — and what evidence must never be enough on its own?

## Minimum sufficient evidence

The policy text itself, showing all three:

1. a **reporting channel** (security email, GitHub Security Advisory, or
   private vulnerability reporting),
2. a **handling process** (how reports are received, assessed, disclosed),
3. a **concrete timeframe** (e.g. acknowledgement within 48 hours,
   coordinated disclosure within 90 days).

Anything less is a claim about a policy, not the policy.

## Contract

| Evidence class | What it proves | Allowed verdict | Why |
|---|---|---|---|
| File exists (`SECURITY.md` located, content unread) | A file is present | **Undecidable** | Existence says nothing about content; the file could be empty or a placeholder |
| File content: channel + process + timeframe | The documented policy itself | **Satisfied** | This is the thing the control asks for |
| File content: missing channel, process, or timeframe | A partial policy | **Not satisfied** | A process with no timeframe, or a timeframe with no channel, does not meet the control as Darnit's own `llm_eval` prompt states it |
| File content: placeholder (`TODO`, "coming soon") or "no process" | Intent, or explicit absence | **Not satisfied** | Pattern words without substance must not pass |
| Signed attestation asserting a policy exists | Who signed the claim | **Undecidable** | A signature proves attribution, not content. There is no path from attestation alone to satisfied |
| Command output (e.g. API shows private reporting enabled) | A platform setting at run time | **Undecidable** | A channel setting is not a documented process or timeframe |
| Command output confirming absence | The policy does not exist | **Not satisfied** | Confirmed absence is a failure, distinct from missing evidence |
| Conflicting evidence (text satisfies, attestation or platform setting contradicts it) | A disagreement | **Undecidable** | Contradiction routes to a human; it never averages into a pass |

## Rules

- **Undecidable is a result, not an error.** It is the human queue. A
  checker that forces every case into pass/fail manufactures false passes
  out of missing evidence. In Darnit's own vocabulary this is WARN:
  `ARCHITECTURE.md` (Conservative-by-Default Philosophy) states "WARN
  means 'we don't know' and is treated the same as FAIL for compliance
  calculations." Undecidable here is that same "we don't know"; the only
  difference proposed is treatment — routed to a human queue with the
  missing evidence class named, instead of only being counted as a fail.
- **No evidence class upgrades itself.** Existence, signature, and settings
  each prove one narrow thing. Only content proves content.
- **Contradiction beats satisfaction.** If any evidence class contradicts a
  satisfying one, the verdict drops to undecidable until a person resolves it.

The executable form of this contract is `evidence_contract.py`, tested by
`tests/test_evidence_contract.py` (8 synthetic-fixture tests: sufficient,
insufficient, placeholder, existence-only, attestation-only,
command-output-only, conflicting, and confirmed-absence cases).

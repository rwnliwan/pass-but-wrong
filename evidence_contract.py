"""Evidence contract prototype for OSPS-VM-01.01 (DisclosurePolicy).

Separate prototype, not Darnit code. It encodes one question: what evidence
is enough to say "the security policy includes a disclosure process"?

Verdicts: SATISFIED / NOT_SATISFIED / UNDECIDABLE.
UNDECIDABLE is a passing outcome for the contract, not an error: it routes
the case to a human instead of guessing. A signed attestation alone can
never produce SATISFIED.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum


class Verdict(Enum):
    SATISFIED = "satisfied"
    NOT_SATISFIED = "not_satisfied"
    UNDECIDABLE = "undecidable"


@dataclass
class Evidence:
    """One bundle of evidence about a repository's disclosure policy.

    file_exists: SECURITY.md (or equivalent) was located. None = not checked.
    file_content: text of that file, if read.
    attestation_signed: a signed attestation was presented.
    attestation_claims_policy: what the attestation asserts, if known.
    command_output: reproducible command result, e.g. an API response showing
        whether private vulnerability reporting is enabled.
    """

    file_exists: bool | None = None
    file_content: str | None = None
    attestation_signed: bool = False
    attestation_claims_policy: bool | None = None
    command_output: str | None = None


_CHANNEL = re.compile(
    r"([\w.+-]+@[\w-]+\.[\w.]+|security advisory|private vulnerability reporting|report form)",
    re.I,
)
_PROCESS = re.compile(r"(disclos|report|contact).{0,80}(process|procedure|timeline|handled|acknowledg)", re.I | re.S)
_TIMEFRAME = re.compile(r"within\s+\d+\s+(hour|day|week)s?|\d+\s*-\s*day\s+(disclosure|timeline|window)", re.I)
_NO_PROCESS = re.compile(r"(no (disclosure )?(process|policy)|do not report|not accepting (security )?reports)", re.I)
_PLACEHOLDER = re.compile(r"\b(TODO|TBD|coming soon|lorem ipsum)\b", re.I)


def _content_verdict(content: str) -> tuple[Verdict, str]:
    if _NO_PROCESS.search(content):
        return Verdict.NOT_SATISFIED, "policy text states there is no disclosure process"
    if _PLACEHOLDER.search(content):
        return Verdict.NOT_SATISFIED, "policy text is a placeholder, not a process"
    missing = []
    if not _CHANNEL.search(content):
        missing.append("reporting channel")
    if not _PROCESS.search(content):
        missing.append("handling process")
    if not _TIMEFRAME.search(content):
        missing.append("concrete response timeframe")
    if missing:
        return Verdict.NOT_SATISFIED, "policy text is missing: " + ", ".join(missing)
    return Verdict.SATISFIED, "channel, process, and timeframe are all documented"


def evaluate(ev: Evidence) -> tuple[Verdict, str]:
    """Apply the evidence contract. Returns (verdict, reason)."""
    # Contradictory evidence never resolves itself: route to a human.
    if ev.file_content is not None and ev.attestation_claims_policy is False:
        verdict, _ = _content_verdict(ev.file_content)
        if verdict is Verdict.SATISFIED:
            return Verdict.UNDECIDABLE, "policy text satisfies, but attestation claims no policy"
    if ev.file_content is not None and ev.command_output is not None:
        if "private_reporting: disabled" in ev.command_output.lower():
            verdict, _ = _content_verdict(ev.file_content)
            if verdict is Verdict.SATISFIED:
                return Verdict.UNDECIDABLE, "policy text promises reporting, platform setting disables it"

    # File content is the only evidence class that can satisfy on its own,
    # because the control is about what the policy says.
    if ev.file_content is not None:
        return _content_verdict(ev.file_content)

    # Confirmed absence is a failure, not a guess.
    if ev.file_exists is False:
        return Verdict.NOT_SATISFIED, "no security policy file exists"
    if ev.command_output is not None and "security_policy: absent" in ev.command_output.lower():
        return Verdict.NOT_SATISFIED, "command output confirms no security policy"

    # Everything below proves existence or assertion, not content.
    if ev.attestation_signed:
        return Verdict.UNDECIDABLE, "signed attestation proves who signed, not what the policy says"
    if ev.command_output is not None:
        return Verdict.UNDECIDABLE, "command output proves a setting, not a documented process and timeframe"
    if ev.file_exists:
        return Verdict.UNDECIDABLE, "file exists, but its content was not read"
    return Verdict.UNDECIDABLE, "no evidence was collected"

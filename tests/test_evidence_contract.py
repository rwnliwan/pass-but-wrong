"""Evidence-contract tests for OSPS-VM-01.01 (DisclosurePolicy).

All fixtures are synthetic. Each test names the evidence class it exercises
and labels the expected verdict. UNDECIDABLE cases are expected to pass:
routing to a human is the correct outcome, not an error.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from evidence_contract import Evidence, Verdict, evaluate

COMPLETE_POLICY = """
# Security Policy
Report vulnerabilities privately to security@example.org or via a
GitHub Security Advisory. Our disclosure process: we acknowledge reports
within 48 hours, assess severity with the reporter, and coordinate public
disclosure within 90 days.
"""


def test_file_content_complete_policy_is_satisfied():
    # Evidence class: file content. Expected: SATISFIED.
    # Channel + process + timeframe are all documented.
    verdict, _ = evaluate(Evidence(file_exists=True, file_content=COMPLETE_POLICY))
    assert verdict is Verdict.SATISFIED


def test_file_content_without_timeframe_is_not_satisfied():
    # Evidence class: file content. Expected: NOT_SATISFIED.
    # A process with no concrete timeframe is insufficient evidence.
    content = "Report issues to security@example.org. Our disclosure process is handled by maintainers."
    verdict, reason = evaluate(Evidence(file_exists=True, file_content=content))
    assert verdict is Verdict.NOT_SATISFIED
    assert "timeframe" in reason


def test_file_content_placeholder_is_not_satisfied():
    # Evidence class: file content. Expected: NOT_SATISFIED.
    # Pattern words are present, but the text is a placeholder.
    content = "Contact us about disclosure. Process and timeline: TODO, coming soon."
    verdict, _ = evaluate(Evidence(file_exists=True, file_content=content))
    assert verdict is Verdict.NOT_SATISFIED


def test_file_existence_alone_is_undecidable():
    # Evidence class: file existence. Expected: UNDECIDABLE.
    # SECURITY.md exists but was not read; existence proves nothing about content.
    verdict, _ = evaluate(Evidence(file_exists=True))
    assert verdict is Verdict.UNDECIDABLE


def test_signed_attestation_alone_is_undecidable():
    # Evidence class: signed attestation. Expected: UNDECIDABLE.
    # A signature proves who signed, never what the policy says.
    verdict, _ = evaluate(Evidence(attestation_signed=True, attestation_claims_policy=True))
    assert verdict is Verdict.UNDECIDABLE


def test_command_output_alone_is_undecidable():
    # Evidence class: command output. Expected: UNDECIDABLE.
    # Private reporting being enabled proves a channel exists, not that a
    # process and timeframe are documented.
    verdict, _ = evaluate(Evidence(command_output="private_reporting: enabled"))
    assert verdict is Verdict.UNDECIDABLE


def test_conflicting_attestation_and_content_is_undecidable():
    # Evidence classes: file content vs signed attestation. Expected: UNDECIDABLE.
    # The text satisfies the control; the attestation claims there is no
    # policy. Contradiction routes to a human, it does not average out.
    verdict, _ = evaluate(
        Evidence(
            file_exists=True,
            file_content=COMPLETE_POLICY,
            attestation_signed=True,
            attestation_claims_policy=False,
        )
    )
    assert verdict is Verdict.UNDECIDABLE


def test_confirmed_absence_is_not_satisfied():
    # Evidence class: command output. Expected: NOT_SATISFIED.
    # Confirmed absence is a failure, distinct from missing evidence.
    verdict, _ = evaluate(Evidence(file_exists=False, command_output="security_policy: absent"))
    assert verdict is Verdict.NOT_SATISFIED

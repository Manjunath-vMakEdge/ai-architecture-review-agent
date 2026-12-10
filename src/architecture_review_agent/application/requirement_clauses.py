"""Small, version-pinned obligation overlay. Canonical policy text stays intact."""

from architecture_review_agent.domain.security_review import RequirementClause
from architecture_review_agent.domain.standards import PolicyChunk

_CLAUSES = {
    "SYN-DP-001": (
        ("encryption", "Encrypt restricted datasets and backups at rest"),
        ("approved-keys", "with keys from the approved key management service."),
        ("key-ownership", "Record key owners"),
        ("key-rotation", "and rotation schedules."),
    ),
    "SYN-IAM-002": (
        ("service-tokens", "Use short-lived workload identity tokens with audience restrictions"),
        ("identity-inventory", "Inventory nonhuman identities and owners."),
    ),
}


def clauses_for(chunk: PolicyChunk) -> tuple[RequirementClause, ...]:
    standard = chunk.standard
    if standard.version != "1.0.0":
        return ()
    clauses = _CLAUSES.get(standard.standard_id, ())
    if any(text not in standard.requirement for _, text in clauses):
        raise ValueError("Requirement overlay does not match the pinned policy.")
    return tuple(
        RequirementClause(
            requirement_id=f"{standard.standard_id}.{suffix}",
            standard_id=standard.standard_id,
            standard_version=standard.version,
            text=text,
        )
        for suffix, text in clauses
    )

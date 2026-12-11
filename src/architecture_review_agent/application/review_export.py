"""Export Markdown while keeping untrusted output inert."""

from architecture_review_agent.domain.security_review import SecurityReviewResult


def review_markdown(result: SecurityReviewResult) -> str:
    def literal(text: str) -> str:
        return "\n".join("    " + line for line in text.splitlines())

    lines = [
        "# Security review",
        "",
        f"Status: `{result.status.value}`",
        "",
        f"Snapshot: `{result.snapshot_id}`",
        "",
        f"Skill: `{result.skill.skill_id}` version `{result.skill.version}`",
        "",
        "## Limitations",
        "",
        *(f"- {entry}" for entry in result.limitations),
        "",
    ]
    if result.metadata:
        lines += ["## Model execution", "", literal(result.metadata.model_dump_json(indent=2)), ""]
    lines += ["## Policies", ""]
    lines += [
        f"- `{chunk.standard.standard_id}` v{chunk.standard.version}" for chunk in result.policies
    ]
    lines += ["", "## Findings", ""]
    if not result.findings:
        lines.append("No findings were retained.")
    for finding in result.findings:
        lines += [
            f"### {finding.standard_id} · {finding.classification} · {finding.proposed_severity}",
            "",
            "References resolved. Semantic support requires human review.",
            "",
            *(
                [
                    "The model assigned the same citation to opposing roles. "
                    "Human review required.",
                    "",
                ]
                if finding.evidence_role_conflict
                else []
            ),
            "Model explanation (unverified)",
            "",
            literal(finding.explanation),
            "",
            "Recommendation",
            "",
            literal(finding.recommendation),
            "",
            "Source references",
            "",
            literal(finding.model_dump_json(indent=2, exclude={"explanation", "recommendation"})),
            "",
        ]
    return "\n".join(lines) + "\n"

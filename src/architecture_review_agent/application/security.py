"""Deterministic security review context construction and execution."""

import json
from collections.abc import Sequence
from hashlib import sha256
from uuid import uuid4

from architecture_review_agent.application.requirement_clauses import clauses_for
from architecture_review_agent.application.retrieve import RetrievalService
from architecture_review_agent.application.validate_findings import validate_candidates
from architecture_review_agent.domain.documents import DocumentRecord, DocumentSnapshot
from architecture_review_agent.domain.security_review import (
    ModelReviewRequest,
    ModelStatus,
    PreparedReview,
    ReviewBudget,
    ReviewEvidence,
    ReviewStatus,
    SecurityReviewResult,
    SkillContext,
    ValidatedFinding,
    ValidationCode,
    ValidationOutcome,
)
from architecture_review_agent.domain.standards import (
    PolicyChunk,
    PolicyDomain,
    PolicyFilter,
    RankingConfig,
    RequirementType,
    RetrievalMode,
)
from architecture_review_agent.ports.model import ReviewModel


class SkillDefinition(DocumentRecord):
    skill_id: str
    version: str
    schema_version: str
    domains: tuple[PolicyDomain, ...]


def evidence_size(evidence: ReviewEvidence) -> int:
    return len(evidence.model_dump_json().encode())


class SecurityReviewService:
    def __init__(
        self,
        retrieval: RetrievalService,
        chunks: Sequence[PolicyChunk],
        definition: SkillDefinition,
        instructions: str,
        budget: ReviewBudget,
        ranking: RankingConfig,
    ) -> None:
        self._retrieval = retrieval
        self._mandatory = tuple(
            chunk
            for chunk in chunks
            if chunk.standard.domain in definition.domains
            and chunk.standard.requirement_type == RequirementType.MANDATORY
        )
        self._filters = PolicyFilter(domains=definition.domains)
        self._instructions = instructions
        self._skill = SkillContext(
            skill_id=definition.skill_id,
            version=definition.version,
            schema_version=definition.schema_version,
            instructions_sha256=sha256(instructions.encode()).hexdigest(),
        )
        self._budget = budget
        self._ranking = ranking

    def prepare(self, snapshot: DocumentSnapshot) -> PreparedReview:
        limitations: list[str] = []
        if snapshot.warnings:
            limitations.append("Extraction warnings may indicate incomplete architecture evidence.")
        if not snapshot.blocks:
            limitations.append("The document contains no extractable architecture evidence.")
        # A bounded sample informs ranking. Mandatory controls have independent coverage.
        query_parts = []
        query_chars = 0
        for block in snapshot.blocks[: self._budget.max_blocks]:
            remaining = 20_000 - query_chars
            if remaining <= 0:
                break
            part = block.text[:remaining]
            query_parts.append(part)
            query_chars += len(part) + 1
        query = "\n".join(query_parts) or "security architecture"
        retrieved = self._retrieval.search(
            query, RetrievalMode.LEXICAL, self._filters, self._ranking
        )
        evidence = ReviewEvidence(
            snapshot_id=snapshot.snapshot_id, blocks=(), policies=(), warnings=()
        )
        # Bound the serialized messages, including escaped instruction content.
        instruction_bytes = len(json.dumps(self._instructions).encode())
        available = self._budget.max_input_bytes - instruction_bytes
        for warning in snapshot.warnings:
            proposed = evidence.model_copy(update={"warnings": (*evidence.warnings, warning)})
            if evidence_size(proposed) <= available:
                evidence = proposed
            else:
                limitations.append("Some extraction warnings exceed the model context budget.")
                break
        choices = {chunk.chunk_id: chunk for chunk in self._mandatory}
        choices.update((hit.chunk.chunk_id, hit.chunk) for hit in retrieved.hits)
        chosen_ids: set[str] = set()
        # Reserve room for architecture when possible. Never split a policy or block.
        policy_budget = (
            min(available, self._budget.max_input_bytes // 2) if snapshot.blocks else available
        )
        for chunk in choices.values():
            proposed = evidence.model_copy(
                update={
                    "policies": (*evidence.policies, chunk),
                    "requirements": (*evidence.requirements, *clauses_for(chunk)),
                }
            )
            if (
                len(evidence.policies) < self._budget.max_policies
                and evidence_size(proposed) <= available
                and evidence_size(proposed.model_copy(update={"requirements": ()})) <= policy_budget
            ):
                evidence = proposed
                chosen_ids.add(chunk.chunk_id)
        if any(chunk.chunk_id not in chosen_ids for chunk in self._mandatory):
            limitations.append("Context limits excluded one or more mandatory policies in scope.")
        if any(hit.chunk.chunk_id not in chosen_ids for hit in retrieved.hits):
            limitations.append("Context limits excluded one or more ranked policy candidates.")
        for block in snapshot.blocks:
            proposed = evidence.model_copy(update={"blocks": (*evidence.blocks, block)})
            if len(evidence.blocks) >= self._budget.max_blocks:
                break
            if evidence_size(proposed) <= available:
                evidence = proposed
        if len(evidence.blocks) != len(snapshot.blocks):
            limitations.append("Context limits excluded architecture blocks from the review.")
        return PreparedReview(
            skill=self._skill,
            corpus_fingerprint=retrieved.corpus_fingerprint,
            evidence=evidence,
            limitations=tuple(limitations),
            ranking=self._ranking,
            budget=self._budget,
            mandatory_policy_ids=tuple(chunk.standard.standard_id for chunk in self._mandatory),
        )

    def run(self, snapshot: DocumentSnapshot, model: ReviewModel) -> SecurityReviewResult:
        prepared = self.prepare(snapshot)
        evidence = prepared.evidence
        execution = None
        findings: tuple[ValidatedFinding, ...] = ()
        outcomes: tuple[ValidationOutcome, ...] = ()
        limitations = list(prepared.limitations)
        if not evidence.blocks or not evidence.policies:
            status = ReviewStatus.INELIGIBLE
            limitations.append(
                "Review requires architecture blocks and policies within the context budget."
            )
        else:
            execution = model.review(
                ModelReviewRequest(
                    skill=prepared.skill,
                    instructions=self._instructions,
                    evidence=evidence,
                    max_output_tokens=self._budget.max_output_tokens,
                )
            )
            if execution.status == ModelStatus.MOCK:
                status = ReviewStatus.MOCK
                limitations.append(
                    "Mock mode prepared evidence without performing architecture analysis."
                )
            elif execution.status != ModelStatus.SUCCESS:
                status = ReviewStatus.FAILED
                limitations.append("Model execution did not produce a complete candidate response.")
            else:
                findings, outcomes = validate_candidates(
                    execution.candidate_json,
                    evidence,
                    {error.candidate_number: error for error in execution.reference_errors},
                )
                if any(item.code == ValidationCode.INVALID_BATCH for item in outcomes):
                    status = ReviewStatus.FAILED
                elif limitations or any(
                    item.code not in {ValidationCode.ACCEPTED, ValidationCode.DUPLICATE}
                    for item in outcomes
                ):
                    status = ReviewStatus.PARTIAL
                else:
                    status = ReviewStatus.COMPLETED
        limitations.append(
            "A reviewer must assess semantic support, applicability and exceptions. "
            "An empty result cannot establish compliance."
        )
        return SecurityReviewResult(
            review_id=str(uuid4()),
            status=status,
            snapshot_id=snapshot.snapshot_id,
            skill=prepared.skill,
            corpus_fingerprint=prepared.corpus_fingerprint,
            retrieval_mode=prepared.retrieval_mode,
            ranking=prepared.ranking,
            budget=prepared.budget,
            model_status=execution.status if execution else None,
            metadata=execution.metadata if execution else None,
            policies=evidence.policies,
            covered_block_ids=tuple(block.block_id for block in evidence.blocks),
            findings=findings,
            validation=outcomes,
            limitations=tuple(limitations),
        )

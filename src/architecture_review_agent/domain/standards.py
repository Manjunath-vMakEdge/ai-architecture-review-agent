"""Policy data, evidence and retrieval contracts."""

from datetime import date
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import Field, StringConstraints

from architecture_review_agent.domain.documents import (
    DocumentRecord,
    ExtractionWarning,
    ParserMetadata,
    Sha256,
    SourceLocator,
)

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
Tag = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9-]{0,39}$")]
Version = Annotated[str, StringConstraints(pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$")]
StandardId = Annotated[str, StringConstraints(pattern=r"^SYN-[A-Z]{2,4}-[0-9]{3}$")]


class PolicyDomain(StrEnum):
    SECURITY = "security"
    IDENTITY = "identity"
    NETWORKING = "networking"
    DATA_PROTECTION = "data-protection"
    APPLICATION = "application"
    RELIABILITY = "reliability"
    OPERATIONS = "operations"
    DELIVERY = "delivery"
    CLOUD = "cloud"
    RESPONSIBLE_AI = "responsible-ai"


class RequirementType(StrEnum):
    MANDATORY = "mandatory"
    RECOMMENDED = "recommended"
    INFORMATIONAL = "informational"


class Standard(DocumentRecord):
    standard_id: StandardId
    version: Version
    effective_on: date
    domain: PolicyDomain
    requirement_type: RequirementType
    title: Text
    description: Text
    applicability_tags: tuple[Tag, ...] = Field(min_length=1, max_length=20)
    applicability: Text
    requirement: Text
    exceptions: Text
    severity_guidance: Text


class EvidenceSource(DocumentRecord):
    source_name: str
    snapshot_id: Sha256
    block_id: Sha256
    locator: SourceLocator
    text_sha256: Sha256


class PolicyEntry(DocumentRecord):
    standard: Standard
    source: EvidenceSource


class Corpus(DocumentRecord):
    fingerprint: Sha256
    parser: ParserMetadata
    entries: tuple[PolicyEntry, ...] = Field(min_length=1)


class ChunkingConfig(DocumentRecord):
    max_chars: int = Field(default=5000, ge=100, le=20_000)
    strategy: Literal["whole-policy-v1"] = "whole-policy-v1"


class PolicyChunk(DocumentRecord):
    chunk_id: Sha256
    content_sha256: Sha256
    text: str
    standard: Standard
    source: EvidenceSource


class PolicyFilter(DocumentRecord):
    domains: tuple[PolicyDomain, ...] = ()
    requirement_types: tuple[RequirementType, ...] = ()
    version: Version | None = None
    applicability_tags: tuple[Tag, ...] = ()

    def matches(self, standard: Standard) -> bool:
        return (
            (not self.domains or standard.domain in self.domains)
            and (not self.requirement_types or standard.requirement_type in self.requirement_types)
            and (self.version is None or self.version == standard.version)
            and set(self.applicability_tags).issubset(standard.applicability_tags)
        )


class RetrievalMode(StrEnum):
    LEXICAL = "lexical"
    SEMANTIC = "semantic"
    HYBRID = "hybrid"


class RankingConfig(DocumentRecord):
    top_k: int = Field(default=5, ge=1, le=100)
    candidate_k: int = Field(default=20, ge=1, le=500)
    rrf_k: int = Field(default=60, ge=1, le=1000)


class EmbeddingIdentity(DocumentRecord):
    provider: Text
    model: Text
    dimensions: int = Field(ge=1, le=8192)


class IndexManifest(DocumentRecord):
    schema_version: int = 1
    corpus_fingerprint: Sha256
    parser: ParserMetadata
    chunking: ChunkingConfig
    chunks_fingerprint: Sha256
    embedding: EmbeddingIdentity
    vector_engine: Text


class RankedChunk(DocumentRecord):
    chunk_id: Sha256
    score: float = Field(allow_inf_nan=False)


class RetrievalHit(DocumentRecord):
    chunk: PolicyChunk
    score: float
    lexical_rank: int | None = None
    semantic_rank: int | None = None


class RetrievalResult(DocumentRecord):
    mode: RetrievalMode
    corpus_fingerprint: Sha256
    index_manifest: IndexManifest | None
    query_source: EvidenceSource | None = None
    query_warnings: tuple[ExtractionWarning, ...] = ()
    hits: tuple[RetrievalHit, ...]

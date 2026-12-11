"""Streamlit ingestion preview for synthetic documents."""

import math
from hashlib import sha256

import streamlit as st

from architecture_review_agent.application.ingest import FORMATS, check_size
from architecture_review_agent.application.review_export import review_markdown
from architecture_review_agent.composition import (
    build_ingestion_service,
    build_security_model,
    build_security_service,
    external_review_configured,
)
from architecture_review_agent.config import ModelProvider, Settings
from architecture_review_agent.domain.documents import IngestionError

st.set_page_config(page_title="AI Architecture Review Agent")
st.title("AI Architecture Review Agent")
st.caption("Synthetic documents only. Semantic verification is pending human review.")
settings = Settings()
service = build_ingestion_service(settings)
upload = st.file_uploader(
    "Synthetic architecture document",
    type=[
        extension[1:] for extension, fmt in FORMATS.items() if fmt in service.limits.enabled_formats
    ],
    max_upload_size=math.ceil(service.limits.max_upload_bytes / (1024 * 1024)),
    disabled=not service.limits.enabled_formats,
)

upload_key = (upload.name, upload.file_id) if upload is not None else None
if st.session_state.get("upload_key") != upload_key:
    st.session_state["upload_key"] = upload_key
    for key in ("snapshot", "security_result"):
        st.session_state.pop(key, None)

if upload is not None and st.button("Extract and preview", type="primary"):
    try:
        check_size(upload.size, service.limits)
        st.session_state["snapshot"] = service.ingest(upload.name, upload.getvalue())
    except IngestionError as exc:
        st.error(exc.issue.message)

if snapshot := st.session_state.get("snapshot"):
    st.text(f"Snapshot {snapshot.snapshot_id}")
    for warning in snapshot.warnings:
        locator = warning.locator
        prefix = f"Page {locator.page}: " if locator and locator.page else ""
        st.warning(prefix + warning.message)
    for index, block in enumerate(snapshot.blocks, 1):
        with st.expander(f"{index}. {block.kind}"):
            st.json(block.locator.model_dump(exclude_none=True))
            st.text(block.text)
            if block.cells:
                st.json(block.cells)
    security = build_security_service(settings)
    prepared = security.prepare(snapshot)
    with st.expander("Standards selected for review"):
        for policy in prepared.evidence.policies:
            st.text(policy.text)
            st.json(policy.source.model_dump(mode="json", exclude_none=True))
    for limitation in prepared.limitations:
        st.warning(limitation)
    providers = [ModelProvider.MOCK]
    if external_review_configured(settings):
        providers.append(ModelProvider.OPENAI)
    provider = st.selectbox(
        "Review model",
        providers,
        format_func=lambda value: (
            f"OpenAI · {settings.model_name}"
            if value == ModelProvider.OPENAI
            else "Mock · no analysis"
        ),
    )
    consent = provider == ModelProvider.OPENAI and st.checkbox(
        "Send selected synthetic excerpts and policies to OpenAI for this review.",
        key=f"consent-{sha256(snapshot.snapshot_id.encode()).hexdigest()}",
    )
    if st.button("Run security review", disabled=provider == ModelProvider.OPENAI and not consent):
        try:
            st.session_state["security_result"] = security.run(
                snapshot, build_security_model(settings, provider, bool(consent))
            )
        except ValueError:
            st.error("The selected provider could not be configured.")

    if result := st.session_state.get("security_result"):
        st.text(f"Review status: {result.status}")
        if result.metadata:
            st.json(result.metadata.model_dump(mode="json"))
        for limitation in result.limitations:
            st.warning(limitation)
        for finding in result.findings:
            with st.expander(
                f"{finding.classification} · {finding.proposed_severity} · {finding.standard_id}"
            ):
                if finding.evidence_role_conflict:
                    st.warning(
                        "The model assigned the same citation to opposing roles. "
                        "Human review required."
                    )
                st.text(f"Model explanation (unverified): {finding.explanation}")
                st.text(finding.recommendation)
                st.json(finding.model_dump(mode="json", exclude={"explanation", "recommendation"}))
        with st.expander("Evidence validation results"):
            st.json([item.model_dump(mode="json") for item in result.validation])
        st.download_button(
            "Download JSON", result.model_dump_json(indent=2), "review.json", "application/json"
        )
        st.download_button(
            "Download Markdown", review_markdown(result), "review.md", "text/markdown"
        )

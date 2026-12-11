# v0.1.0 release preparation

Repository description

> Experimental offline-first enterprise architecture review workbench with synthetic standards, source-addressable evidence, and reproducible AI evaluation.

Suggested topics: `ai-engineering`, `enterprise-architecture`, `architecture-review`,
`rag`, `structured-outputs`, `llm-evaluation`, `fastapi`, `streamlit`, `python`.

## Publication checklist

- [ ] Obtain explicit approval for public publication and confirm the GitHub owner/repository. Use an empty target if creating a new public repository.
- [ ] Approve disclosure of historical Git author and committer metadata and the project author attribution. Older commits include a personal email address and a local machine-style email domain. This metadata is outside the tracked files and becomes visible when publishing the existing history. Git history and evaluation tags were preserved. If redaction is required, agree on a separate provenance-preserving publication strategy before pushing.
- [x] Keep local dotenv, raw run exports, local operator scripts, assessment key, and generated caches outside the source release. Ship only curated synthetic replay and reports.
- [x] Preserve archived benchmark reports, dataset and corpus hashes, and historical evaluation tags. Keep the blinded package and unblinding key private and separated for independent review.
- [x] Verify locked installs, offline tests, API and UI startup, mock processing and synthetic replay.
- [ ] Review the GitHub Actions result on the publication branch or PR after an authorized push. CI uses a frozen semantic-extra install and offline tests. Local checks do not attest a hosted run.
- [ ] Verify the final remote points to the reviewed release commit before creating the release. Release assets are GitHub's source archives. If distributing a prebuilt image or dependency bundle later, review [third-party notices](THIRD_PARTY.md).

## Local engineering checks

```bash
uv sync --locked --dev
uv run --no-sync pytest
uv sync --locked --dev --extra semantic
uv run --no-sync pytest
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync mypy src
uv lock --check
git diff --check
```

For a private container smoke, publish the container port only on host loopback.

```bash
docker build -t aara-release-candidate:0.1.0 .
docker run --rm -p 127.0.0.1:8000:8000 aara-release-candidate:0.1.0
curl --fail http://127.0.0.1:8000/readyz
```

## Publish only after approval

Replace `OWNER` with the approved account. Check the authenticated account and
destination before modifying either remote. Use these commands for a new
empty repository. If the destination already has a protected main branch,
push the reviewed branch, merge through its approved PR process, and tag the
reviewed merge commit after CI succeeds.

```bash
release_repo=OWNER/ai-architecture-review-agent
release_branch=codex/portfolio-release-v0.1.0
git switch "$release_branch"
git status --short
git log -1 --oneline
gh auth status

# Run create only when the target does not already exist.
gh repo create "$release_repo" --public \
  --description "Experimental offline-first enterprise architecture review workbench with synthetic standards, source-addressable evidence, and reproducible AI evaluation."
git remote add publication "https://github.com/${release_repo}.git"
git remote get-url publication
git push publication "${release_branch}:refs/heads/main"
# Preserve the existing milestone evaluation source tags.
git push publication 'refs/tags/milestone-*:refs/tags/milestone-*'
gh repo edit "$release_repo" --add-topic ai-engineering,enterprise-architecture,architecture-review,rag,structured-outputs,llm-evaluation,fastapi,streamlit,python

# After required hosted CI passes, tag the reviewed commit.
git tag -a v0.1.0 -m "AI Architecture Review Agent v0.1.0" "$release_branch"
git push publication refs/tags/v0.1.0
gh release create v0.1.0 --repo "$release_repo" --verify-tag --prerelease \
  --title "AI Architecture Review Agent v0.1.0" --notes-file docs/RELEASE_NOTES_v0.1.0.md
```

## Repository and history review

The December 11, 2026 review scanned the tracked tree and locally reachable
history and reflogs, including binary fixture text and metadata. It also
checked ignored run artifacts and ZIP members without echoing matched values.
The checks covered credential signatures and assignments, credential-bearing
URLs, tracked dotenv, personal paths, private addresses and organization
markers. Targeted inspection covered fixture generators, policy provenance,
binary metadata, placeholder test credentials, project attribution and Git
author/committer metadata. This was a local pattern and content review. It
does not guarantee detection of arbitrary secrets or cover remote-only history.

- No real credential, confidential architecture document, deployment-specific
  internal address, or employer material was identified in the reviewed files.
  Repository architecture material and policy data are fictional. Test-only
  credential assignments are placeholders. The third-party BM25 link contains
  a university website path that resembles a home directory.
- A local dotenv and raw run exports exist and are Git-ignored. The Docker build
  excludes these paths. One ignored operator runner contains a personal local
  path. The shipped replay omits local paths, raw envelopes and provider
  request IDs. Its input and citations are checked against the synthetic
  fixture and corpus.
- Existing copyright and author attribution are preserved. The Git metadata
  disclosure decision above is the publication privacy gate. No history was
  rewritten, since evaluation source identity depends on those commits.
- Runtime dependencies serve the API, UI, provider transport, parsing,
  validation or install/runtime support. Chroma stays optional. The fixture
  generator stays in test tooling. The source release ships no vendored
  package or image. [License and attribution details](THIRD_PARTY.md)

## Release-candidate verification record

- Fresh Python 3.12.11 default and semantic-extra environments installed with
  `uv sync --locked --offline --dev` and the semantic extra using a warm package
  cache. Both used the committed lockfile.
- FastAPI and Streamlit started on loopback from the fresh default environment
  with no dotenv in the launch directory and no OpenAI API key. FastAPI accepted
  the synthetic PDF, DOCX and Markdown fixtures. Birch Ledger produced three
  blocks, 14 selected policies, matching preview/review snapshot IDs and an empty
  mock result. An external-review request returned HTTP 403. Streamlit health
  and an AppTest upload, preview and mock run passed. A separate API check with
  the environment cleared verified that the unconfigured default is mock.
- The existing Dockerfile built locally. The image ran as UID 65532 with
  Docker networking disabled. Container-local readiness and Birch Ledger mock
  review passed. The runtime image omitted dotenv and archived evaluation data.
- The existing GitHub Actions workflow parsed with read-only repository
  permissions and the expected frozen dependency, lint, format, type and test
  steps. Hosted CI remains to be verified after publication approval.
- Seven Mermaid source blocks and local Markdown links passed static checks.
  GitHub's rendering is part of post-push review.
- Default offline pytest passed with 350 tests, one optional Chroma skip and
  90.56% coverage. The semantic-extra suite passed with 351 tests and 92.87%
  coverage. The default suite reported the existing Starlette test-client
  deprecation warning. Ruff lint and format, mypy, offline lockfile validation
  and Git whitespace checks passed.
- The release-preparation commit uses the configured author name with a
  generic noreply address for author and committer. Earlier Git metadata
  remains unchanged.

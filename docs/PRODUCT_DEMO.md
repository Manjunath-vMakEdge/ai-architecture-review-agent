# Five-minute principal engineering demo

## Local setup

Run commands from the repository root. The default configuration uses the offline mock. Install locked dependencies first with `uv sync --locked`. Use loopback for this unauthenticated local demo.

For a credentialed session, load the API key without echoing it or placing it in shell history. This example uses the workspace's zsh shell. Run it separately in each shell launching a credentialed process, or use your local secret manager to supply the environment variables.

```zsh
read -rs 'OPENAI_API_KEY?OpenAI API key: '
printf '\n'
export OPENAI_API_KEY
read -r 'AARA_MODEL_NAME?Responses model ID with Structured Outputs: '
export AARA_MODEL_NAME
export AARA_MODEL_PROVIDER=openai
export AARA_ALLOW_EXTERNAL_REVIEW=true
export AARA_OPENAI_ENDPOINT=https://api.openai.com/v1/responses
```

Set `AARA_INPUT_USD_PER_MILLION` and `AARA_OUTPUT_USD_PER_MILLION` only when you have verified pricing for the selected model and tier. Otherwise cost is null. If using the supported local `.env` file, set owner-only permissions before editing with a local editor. Never share or stage it. Clear the credential from a shell after the session with `unset OPENAI_API_KEY`.

```bash
uv run uvicorn architecture_review_agent.api:app --host 127.0.0.1 --port 8000
# In a separate terminal
uv run streamlit run src/architecture_review_agent/ui.py --server.address 127.0.0.1
```

## Single review and benchmark

Preview is offline. The default review request explicitly returns a mock preview. Only send the last request after configuring the provider and consenting to send synthetic architecture and selected policy evidence to OpenAI.

```bash
curl -fsS -F 'file=@tests/fixtures/security-review-example.md' \
  http://127.0.0.1:8000/v1/security-reviews/preview

curl -fsS -F 'file=@tests/fixtures/security-review-example.md' \
  http://127.0.0.1:8000/v1/security-reviews

mkdir -p artifacts
curl -fsS -H 'X-Allow-External-Review: true' \
  -F 'file=@tests/fixtures/security-review-example.md' \
  'http://127.0.0.1:8000/v1/security-reviews?provider=openai' \
  -o artifacts/security-review-live.json
```

Inspect both `status` and `model_status` in the saved result. A successful HTTP response can carry a failed or partial review. Use Streamlit for the Markdown export. The benchmark requires the same server-side environment and its own explicit consent flag. Run selected cases again without changing labels to measure variability.

```bash
uv run aara-security-eval tests/fixtures/security-eval-v1.json \
  --send-synthetic-to-openai --include-results > artifacts/security-eval-live.json

for run in 1 2 3; do
  uv run aara-security-eval tests/fixtures/security-eval-v1.json \
    --send-synthetic-to-openai --scenario plain-db --scenario injection --include-results \
    > "artifacts/security-eval-repeat-$run.json" || break
done
```

Compare retained standard IDs and classifications, cited excerpts, validation outcomes, and usage across repeats. Exact output text can vary even with identical inputs. Full per-case results include synthetic evidence and belong in the ignored artifacts directory.

## Interview walkthrough

| Time | Action | Engineering point |
| --- | --- | --- |
| 0:00–0:45 | Open Streamlit and upload [Birch Ledger](../tests/fixtures/security-review-example.md). Click **Extract and preview**. | Establish the architecture review problem and synthetic trust boundary. |
| 0:45–1:30 | Open the architecture block and show its line range and snapshot ID. Open **Standards selected for review** and find SYN-DP-001. | Explain that BM25 ranks candidates and mandatory-domain coverage keeps mandatory controls in consideration. Point to the policy's stable source locator. |
| 1:30–2:30 | Select the configured model, read the disclosure, consent, and run. If running offline, select Mock and say that it previews context without generating findings. | Show the difference between an external execution and a no-key preview. |
| 2:30–3:45 | Inspect a retained finding, the policy version, the excerpt and its locator. If the model misses or misclassifies it, show that outcome and explain the follow-up. | Source checks establish provenance. A human assesses applicability, exceptions and semantic support. |
| 3:45–4:30 | Open execution metadata and download both reports. | Discuss latency, token counts and when cost has a defensible estimate. |
| 4:30–5:00 | Close with the default-off disclosure boundary, the no-tools design and the current validation state. | Explain the next evidence gate using the [evaluation record](EVALUATION_RESULTS.md). |

Rehearse in mock mode before the interview. If a live model is unavailable, use the controlled end-to-end test to explain the expected findings and validation boundary. Label it as a fixture.

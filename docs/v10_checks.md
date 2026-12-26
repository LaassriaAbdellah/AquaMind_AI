# V10 — Assistant with controlled tools (26/12/2026)

No language model is used. The roadmap allows this deterministic fallback; no LLM is validated.

## V10-01 — Documents
- configs/corpus.json: five project documents and the WMO SPI User Guide (WMO-No. 1090, © WMO 2012; kept in data/external/corpus/, not in Git; PDF SHA-256 recorded). Page text extracted once with pypdf into wmo_spi_pages.json.
- One passage per section or PDF page, with source, date, heading and file hash. BM25, no dependency. Returns nothing unless two query terms match.
- No FAO manual: it serves the crop estimate of V08; V08 was built later without adding a manual.

## V10-02 — Tools
get_zone_status, get_forecast, run_scenario, retrieve_documents. Unknown tool or argument refused; missing data gives a reason. Nothing is written or actuated.

## V10-03 — LangGraph
route, execute, synthesise. Rules choose the tool from the question only; decimals of calculated values are checked against the tool result. LangSmith tracing is forced off. Available through the Assistant screen and POST /api/v1/chat (packages: requirements-agent.txt).

## V10-04 — Evaluation
- 15 questions fixed before the first run (configs/agent_eval.json); answers in docs/v10_04_results.json (scripts/evaluate_agent.py).
- 14/15 on expected tool and outcome, on the first run and after the fix below. The failure: an off-topic question went to document search, which abstained.
- After the first run, reading the answers showed only title pages for the WMO question. Fixed: cover pages skipped, excerpt starts near the matched word.
- **The score measures routing and abstention, not whether an answer is useful.** The WMO question about record length is still not answered by the passages shown.
- The questions were written by the developer: not an independent evaluation.

## Tests
tests/test_agent_tools.py and tests/test_agent_graph.py (refusals, hostile document text, chat endpoint). Suite: 169 passed, 5 database tests skipped.

## Limits
Keyword rules and word matching: unusual phrasing, synonyms or another language can fail. No conversation memory.

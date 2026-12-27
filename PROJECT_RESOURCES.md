# OpsPilot v0.2 — incident response console

V3: V3 adds loopback HTTP fault captures (eval.capture_lab), complete/partial/conflicting evidence stress tests, line-linked evidence and abstention. Default UI runs the evidence gate; legacy API default remains the original agent. Follow the parent upgrade guide for updated examples and limitations.
## Try it
1. The workspace defaults to an authored checkout API scenario.
2. Select DB pool or DNS failure. Read the incident logs.
3. Investigate with evidence-verifying agent; inspect selected source, log matches and actual tool observations.
4. Remove one of the matched signals. Re-run. The verdict should become unverified.
5. Switch to BM25 query + logs for a same-information comparison. The Evaluation tab reruns the original 36-case controlled benchmark.
6. Pipeline and Resources tabs explain model lifecycle and data.

## Data and model
Six authored production-style scenario records in src/scenarios.py are excluded from the fixed benchmark. Six small runbooks and the controlled benchmark are in src/pipeline.py. The app builds lexical term weights, not a trained LLM. No actual infrastructure is accessed.
- Loghub (research): https://github.com/logpai/loghub — real system logs and anomaly annotations for offline analysis. Raw corpus may not be sanitized. Do not copy entire logs into a public demo or assume anomaly labels equal root causes.
- Official Kubernetes troubleshooting: https://kubernetes.io/docs/tasks/debug/ — author your own source-linked incident runbooks.
- Actual LangGraph mode: `pip install -r requirements-agent.txt`, `export ALLOW_LANGGRAPH=1`, restart. Optional install not tested in packaging.
- LLM mode: start your authorized chat-completions server separately. Set ALLOW_LLM=1, LLM_BASE_URL and LLM_MODEL; see README. The endpoint must return valid JSON. Selection is bounded to six runbooks; no shell, external execution or automatic remediation.
- For a stronger RAG project, build a versioned set of incident reports + ground-truth root causes and source-linked runbooks; separate train/dev/test by incident, not individual log lines. Compare BM25 vs dense embeddings vs hybrid, measure retrieval recall@k, cause accuracy and abstention. Fine-tune only if independently measured benefit warrants it.

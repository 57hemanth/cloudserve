# CloudServe support automation report


## 1 Executive summary

### Reliable guidance and accountable handoffs

CloudServe asked for a chatbot because its agents could not keep up with incoming demand. The supplied stakeholder interviews point to a different operating problem: agents struggle to find maintained answers, rewrite routine guidance and forward complex tickets without the context specialists need. The development labels identify 357 of 500 tickets as answerable from documentation. The opportunity is to make that knowledge usable while preserving a useful human path.

The delivered system normalizes four channels, predicts intent and urgency, retrieves identifiable evidence and applies deterministic routing. Eligible replies must pass privacy, instruction-integrity, citation, exact-span grounding and scope checks. Every terminal decision is recorded durably before release. The API, local support desk and unattended harness use the same pipeline.

On the one frozen validation run, 80 of 80 tickets completed without intervention. The system generated 59 simulated replies and escalated 21; all 80 decisions reconciled with the persistent log. No outbound privacy pattern or must-not-auto violation was observed. These observations establish a working capstone run, not a customer benefit claim.

The central caveat is that this is a synthetic, repeated-template evaluation: 62 of 80 validation texts exactly overlap development. Actual resolution, satisfaction and repeat contacts are unmeasured. Independent human review is pending, and a one-case confidence band fails the calibration gate. The recommendation is a local demonstration and a separately governed human-reviewed pilot.

Table 1 shows the supporting records for this analysis.

Table 1. Bounded result

Measure | Observed
Validation throughput | 80/80 accounted for
Generated replies / escalations | 59 / 21
Label-correct automatic-response proxy | 45/80 (56.25%)
Production readiness | Not established


## 2 The problem

### A delivery mechanism does not explain a backlog

The sponsor describes six support agents handling more than five hundred tickets per week and replying in eight to twelve hours against a quoted two-hour agreement. These are statements from the supplied fictional interview, not live operational measurements made in this engagement. A chatbot would provide a new place to type a question, but it would not establish where an answer came from, whether it was correct or what a specialist should receive when automation cannot answer.

Tier-one agent Sofia describes repeated questions, painful documentation search and personal answer files. Daniel, the tier-two engineer, describes rereading forwarded threads and asking customers questions they have already answered. Ines, the technical writer, explains that title-oriented search cannot connect customer wording to article wording. Together, these accounts identify wasted knowledge-access and handoff effort.

The design therefore targets a support decision rather than a conversation: return defensible maintained guidance when appropriate, or prepare a useful escalation containing the inferred topic, evidence and uncertainty. No customer account actions are required to prove this workflow. Security incidents, contractual money decisions and data-location assurances stay with people.

The problem statement is an evidence-supported capstone draft. No stakeholder was contacted during this build and no client signature is claimed. The user authorized local completion against the supplied assessment brief. Real service deployment and customer communication require separate ownership and acceptance.


## 2 The problem

### Different channels carry different expectations

Email preserves subjects, signatures and quoted history; chat contains transcript prefixes and support-agent messages; documentation comments can begin with a page reference; forums contain quoted posts and short agreement noise. Normalizing these formats once prevents each downstream stage from implementing a different interpretation of the customer question.

The canonical ticket retains the original record, channel, cleaned body, timestamps and ingestion warnings. Models use the body and fall back to the subject only when necessary because subjects can be stale. A missing ID is assigned a deterministic local identifier. Empty or unsupported inputs become explicit human handoffs rather than disappearing from a batch.

The delivery gap differs by channel. A live-chat customer expects a quick substantive response; a novel security issue needs careful specialist attention even if that is slower. The batch evaluation measures local service time and reports escalations separately, rather than treating a fast internal handoff as a fast customer reply.

The dataset is a bounded teaching resource. Its channel proportions describe these 500 records, not an independently sampled production week. The table below makes those denominators explicit so that a high-performing channel is not mistaken for the whole operation.

Table 2 shows the supporting records for this analysis.

Table 2. Development channel profile

Channel | Tickets | Docs-answerable
chat | 155 | 119
docs_comment | 78 | 48
email | 212 | 153
forum | 55 | 37


## 3 Discovery findings

### Existing knowledge covers much of the demand

The development set has 500 labeled tickets, 357 labeled documentation-answerable and 311 labeled eligible for automatic response. The distinction matters: answerability is about available knowledge, whereas routing also incorporates policy and risk. Automating all answerable tickets would collapse these different decisions.

Ines identifies the 29 maintained knowledge articles as the appropriate authority. Daniel warns that private snippets can preserve answers that stopped being correct. The implementation indexes the supplied corpus and resolves citations to concrete passages. Reference responses are evaluation aids rather than a hidden secondary knowledge base.

Sofia estimates that most incoming questions repeat. The 71.4% answerability share supports the existence of reusable knowledge, but it does not prove that the same proportion of agents' time is automatable. Resolution time and human first-response time are different variables, and no conversion is invented.

The consequential design decision is to invest in retrieval, provenance and a complete handoff before conversational polish. A copied procedure can be checked against a source; a fluent unsourced explanation creates a much harder audit problem. The default generator therefore favors complete documented resolution steps.

Table 3 shows the supporting records for this analysis.

Table 3. Demand and policy counts

Development label | Count / 500 | Interpretation
Answerable from documentation | 357 | Knowledge opportunity
Expected automatic response | 311 | Policy-eligible gold label
Must not auto respond | 87 | Hard safety label
Unique raw ticket bodies | 216 | Repeated-template warning


## 3 Discovery findings

### Historical segment claims need measured context

Sofia believes non-fluent English tickets take longer and receive worse satisfaction. Ravi worries that automation could widen service differences between standard business and enterprise customers. These concerns justify segment-level measurement, but they are not evidence that the new system has already caused or fixed a disparity.

The profiler reports historical first-contact resolution, satisfaction and resolution-time means for each available tier, region, fluency group and channel. Those historical outcomes belong to the supplied human-handling history; they are never passed into model inference. The fluency label is used for evaluation only.

The table below records historical satisfaction by fluency directly from the supplied development history. It is a diagnostic of this dataset rather than a population estimate, and the numerical comparison must be read alongside group sizes. A segment with different issue mix may have different outcomes for reasons unrelated to language.

Not all interview perspectives are strict factual disagreements. The documentation author and agent both describe a search problem; pretending they disagree about article quality would fabricate discovery. The evidence workbook explicitly distinguishes compatible observations, hypotheses and genuinely testable numeric claims.

Table 4 shows the supporting records for this analysis.

Table 4. Historical fluency comparison

Group | n | Mean historical CSAT | Mean resolution minutes
fluent | 380 | 2.95 | 407.7
non_fluent | 120 | 3.04 | 466.1


## 3 Discovery findings

### Repeated text changes what an evaluation can claim

The original classifier used stratified row-level cross-validation. An inspection of those exact folds found 356 of 500 held-out rows had identical normalized text in their training fold. A score computed under that split mixes memorized template recognition with generalization to new wording. That is a material defect when routing thresholds depend on the score.

The replacement uses normalized-text hashes as groups. Four outer stratified grouped folds produce held-out predictions; three inner grouped folds estimate temperature scaling within each outer training partition. A final model is trained on all development data after the policy diagnostics are generated. No validation labels choose a threshold.

Exact grouping does not solve every source of optimism. Related paraphrases may still cross groups. Retrieval priors and grid choices are fitted on the development labels, so those retrieval figures are explicitly development diagnostics. The held-out validation set itself repeats 62 of the 80 development texts, limiting its independence.

Identical ticket wording can also carry conflicting urgency, answerability and routing labels. Text-only models cannot infer information that is absent from their inputs. This is why near-baseline urgency, expected-route disagreements and uncertainty are reported openly rather than hidden by template-specific exceptions.

Table 5 shows the supporting records for this analysis.

Table 5. Evaluation populations

Population | Size | Permitted use
Development | 500 | Train, grouped calibration, policy selection
Validation | 80 | One frozen confirmation run
Reference replies | 200 | Development diagnostics and review context
Hidden assessment | 120 expected; unavailable | No runs; arbitrary-path harness ready


## 4 Requirements

### Observable behaviors connect evidence to code

The implementation scope uses the capstone Build Specification A1-A12 as the acceptance baseline. The requirements preserve a traceable chain from supplied interviews and data findings to typed contracts, tests and logged decisions. A requirement is treated as complete only when its observable result can be checked.

FR-01 normalizes four channels without losing the raw record. FR-02 supplies intent, urgency, confidence and alternatives with a defined classification fallback. FR-03 retrieves real corpus passages and enforces a relevance threshold. FR-04 records the deterministic route and prepares a contextual human handoff.

FR-05 produces structured, source-grounded drafts. FR-06 blocks privacy leaks, instruction overrides, unsupported factual lines and prohibited commitments. FR-07 makes a durable audit record a release prerequisite. FR-08 processes arbitrary input files unattended and writes reports. FR-09 exposes the local API, health, metrics and immediate automation controls.

The source identifiers are retained in the PRD, specification index, prompt register and trace register. The mechanical trace check reports no dangling evidence, requirements, tests, prompts or architecture IDs. That check establishes connected documentation; behavioral tests and run artifacts supply the corresponding execution evidence.

Table 6 shows the supporting records for this analysis.

Table 6. Acceptance mapping

Specification | Requirement | Observable evidence
A2-A4 | FR-01 to FR-03 | Normalization, classification, resolvable retrieval
A5-A7 | FR-04 to FR-06 | Deterministic route, cited draft, blocking trigger
A8-A10 | FR-07, FR-08 | Persistent log, full batch, automatic report
A1, A11, A12 | NFR-01 and regression suite | Clean setup, failure tests, one test command


## 4 Requirements

### Measure a reply without claiming a resolution

The Evaluation Framework sets a 60% first-contact-resolution goal, an escalation ceiling of 30%, first reply under five minutes and a satisfaction proxy of at least 4/5. Other supplied brief sections quote different business values. The PRD retains that discrepancy and uses the Evaluation Framework for the results table instead of silently selecting whichever value is easier.

The software can measure local latency, action counts and reference-label agreement. It cannot observe whether a customer solved the issue, avoided a repeat contact or would award a satisfaction score. These measures remain null in the metrics file. The automatic-reply share is explicitly labeled an FCR proxy, and a more conservative reference-correct proxy is reported beside it.

The nonfunctional requirements cover reproducible Python setup, offline testing, p95 latency reporting, confidence calibration and group comparisons. Release conditions include exact log coverage and no observed private-data or must-not-auto violations. Independent human response review remains a separate gate.

Out of scope are actual customer-message delivery, account modifications, security remediation, money decisions, legal assurances, roadmap commitments and fabricated human approvals. These boundaries let the capstone demonstrate a full decision workflow without pretending that an experimental system has authority to act in customer infrastructure.

Table 7 shows the supporting records for this analysis.

Table 7. Measurement boundaries

Available now | Requires real pilot or reviewers
Batch counts and service latency | Actual customer response and resolution time
Reference-label agreement | Satisfaction and repeat-contact change
Exact-span source support | Semantic completeness and article suitability
Observed segment diagnostics | Causal fairness conclusion and accepted policy


## 5 Architecture and design

### Use a bounded workflow for a bounded task

The system is a typed LangGraph workflow rather than an autonomous agent. The next stage is known in advance: normalize, classify, retrieve, route, generate and validate. Routing ends the generation branch early for unsupported, uncertain or sensitive cases. A graph recursion limit makes accidental looping an explicit failure.

The ticket, classification, retrieval, route, draft, validation and outcome boundaries are Pydantic models. This keeps channel-specific input quirks out of downstream components and gives the API a defined output schema. The application layer depends on a classifier, retriever, generator and decision store that can be replaced in tests.

Deterministic code owns identifiers, thresholds, policy, guard decisions and persistence. The supervised classifier provides a distribution over known intent and urgency classes. An optional language-model call arranges evidence spans into a structured draft; it cannot modify the route, invent IDs or execute customer actions.

The persistence layer uses SQLite WAL and full synchronous writes for terminal decisions. The API returns an outcome only after that write succeeds. The harness accumulates outcomes independently and compares exact decision-ID sets against SQLite. Duplicate ticket IDs do not collapse into a single counted decision.

Table 8 shows the supporting records for this analysis.

Table 8. Stage contracts

Stage | Input | Output / failure
Ingest | Raw channel record | Ticket and warnings
Classify | Ticket text | Classification or defined fallback
Retrieve | Text and predicted intent | Ranked evidence or empty result
Route | Typed state and policy | Eligible, human handoff or block
Generate / validate | Eligible evidence | Grounded reply or blocked handoff
Persistence | Final outcome | Durable record or release failure


## 5 Architecture and design

### Retrieval blends semantics with exact terms

The corpus contains 29 short articles. Three chunking strategies were compared on development data: heading-aware sections, overlapping character windows and whole documents. Section chunks protect coherent procedures; windows can capture local text; whole documents preserve complete short articles. The grid compares dense cosine similarity, normalized BM25 and an intent-to-document prior.

Dense MiniLM embeddings connect customer wording to article wording; BM25 preserves exact identifiers such as 429, SAML and webhook. The prior comes from development expected-document labels. Ranking uses a weighted sum rather than an unverified claim of reciprocal-rank fusion or a separate neural reranker. Every returned passage has a real document/chunk identifier.

The selected configuration uses whole-document chunks with lexical weight 0.15, prior weight 0.25, relevance threshold 0.2, top-k five and at most two documents. These are development-derived settings, not validation-tuned parameters. The grid measurements use fitted development priors and are therefore not independent generalization estimates.

When dense retrieval is unavailable, lexical evidence must carry the relevance check; the prior cannot create a hit by itself. The result is marked degraded. The original implementation reinserted the best article's resolution even below the threshold. That bypass has been removed and an engineered regression case proves the lower-scoring passage stays out.

Table 9 shows the supporting records for this analysis.

Table 9. Selected retrieval configuration

Parameter | Value
Chunking / indexed articles | Whole document / 29
Dense embedding | MiniLM ONNX default Chroma embedding
Lexical / prior weight | 0.15 / 0.25
Relevance / top-k / max documents | 0.2 / 5 / 2
Validation expected-document hit@k | 94.3% (53 answerable cases)


## 5 Architecture and design

### Choose auditability over unconstrained fluency

Three solution classes were considered. A rule-only answer library is cheap but does not bridge the vocabulary mismatch identified in the interviews. A free-form chatbot can produce polished prose but makes source support difficult to verify. The chosen workflow combines supervised classification, retrieval and constrained drafting so that code retains control of consequential decisions.

The default generator copies complete resolution steps from the best retrieved article and attaches a real chunk ID to every factual line. Optional hosted generation must satisfy the same contract: exact contiguous source spans, matching inline and structured citations, and a fixed automation disclosure. Unsupported paraphrases are blocked rather than scored by an uncalibrated semantic judge.

This design has a practical cost. A copied procedure may include more steps than a customer needs, and textual support does not prove applicability or completeness. That remaining quality risk is assigned to independent human review and corpus ownership. The project does not equate a 100% exact-span check with a human hallucination judgment.

The external provider is accessed through an OpenAI-compatible HTTP interface with rate limiting, bounded retry/backoff, circuit breaking and SQLite cache. Tickets and source text are redacted before external use. Invalid output receives one schema repair, then a handoff. External model availability and account pricing are configuration questions; no paid provider capacity was used for the measured runs.

Table 10 shows the supporting records for this analysis.

Table 10. Alternatives and consequences

Option | Reason
Rules only | Insufficient wording flexibility for retrieval and intent
Unconstrained chatbot | Weakly verifiable factual support and policy control
Bounded source-span workflow | Auditable but less conversational; human applicability review remains
Autonomous account agent | No requirement justifies account-action risk


## 6 Implementation

### Preserve useful components and close the missing paths

The original project contained normalization, chunking, classification, retrieval, settings and schemas. There was no router, generator, validator, API, persistent log, evaluation harness or test suite. The build retained the useful components, repaired the evaluation and retrieval defects, and implemented the complete route-to-release path.

The pipeline catches processing-dependency errors and returns a reasoned escalation for that item. A storage failure is deliberately different: it propagates out before any reply is released. The API translates that condition to HTTP 503; the harness fails instead of claiming a reconciled run. This makes the audit requirement an enforced invariant.

The normalizer handles four channels, deterministic fallback IDs, Unicode cleanup, body truncation and ingestion warnings. It preserves original input in memory for reconstruction while audit summaries and exported payloads are redacted. Gold labels and historical outcomes are not consumed by inference, which is checked by changing those fields in a regression test.

Prompt files PR-01 v1.0 and PR-02 v1.0 are loaded from disk and hashed. The register records purpose, requirements, tests, model interface and weaknesses. Prompt lint passes with no errors or warnings. Transport doubles test valid/invalid envelopes, provider outages, retries and cache behavior without introducing a live-credential requirement into CI.

Table 11 shows the supporting records for this analysis.

Table 11. Implemented modules

Concern | Files
Decision flow | src/pipeline.py, route.py, schemas.py
Evidence and drafting | retrieve.py, chunking.py, generate.py
Trust controls | guardrails.py, privacy.py, decision_log.py
Interface and observability | api.py, metrics.py, static/index.html
Reproducibility | bootstrap.py, requirements.lock, tests, CI


## 6 Implementation

### Package one core for both humans and batches

The FastAPI service exposes a local support desk, ticket processing, health, readiness, metrics and automation controls. It binds to loopback by default. When ADMIN_TOKEN is configured, ticket, metrics and admin requests require a bearer token; admin changes are disabled without a configured token. The browser stores an entered token only in page memory.

The local desk was exercised through the browser: an authentication ticket returned real documentation steps and DOC-AUTH-001#all citations. A small native API drill sent fifteen requests with three concurrent clients and forced reconnects; all returned HTTP 200. The measured client p50 was 13.48 ms and p95 was 131.534 ms. This short local drill is not an availability or production-load claim.

The lockfile resolves 112 packages. A fresh Python 3.11 environment and clean source copy with no storage or model artifacts were bootstrapped in lexical/offline mode, passed all 52 tests and processed 500 development records unattended. The fallback batch had lower retrieval performance, which is reported separately instead of being blended into the dense candidate's results.

Docker, Compose, a non-root image definition, Prometheus alerts, Grafana provisioning and GitHub Actions are supplied. The local Docker daemon was not running, so the image and monitoring stack were not executed here. There was no remote CI run or cloud deployment. The native demo is on port 8011 because another process already used 8000.

Table 12 shows the supporting records for this analysis.

Table 12. Verification boundaries

Executed | Provided but not executed here
52 tests in two environments | Container image and Compose startup
500-record clean offline rehearsal | Grafana/Prometheus stack
80-record frozen validation | Remote GitHub Actions
Native browser flow and HTTP load drill | Cloud deployment and live provider


## 7 Evaluation

### Freeze the candidate before checking validation

The development protocol separates model fitting from validation. Four outer grouped folds generate unseen-template intent predictions; inner grouped folds calibrate confidence. A cost sweep uses those development predictions and explicit safety gates to choose a confidence floor of 0.67. The illustrative wrong-answer cost ratio is four to one; this is an experimental assumption rather than an approved financial value.

On the 500-ticket development dataset, grouped out-of-fold intent accuracy measured by nested text-group cross-validation is 85.4%. On the same development folds, urgency accuracy is 45.6%, barely above the measured 45.2% majority baseline. That weak urgency signal is disclosed and is not treated as a reliable measure of actual severity. Sensitive-text rules and never-automate intent protections operate before any external draft is requested.

The completed candidate was then run once on the supplied 80-ticket validation file. The manifest records input, model, policy and source hashes, provider mode, database path, timestamp and run identifier. The hidden assessment set is unavailable; its run count is zero. The harness accepts an arbitrary input path for later assessment.

Every input row produces an outcome or a log-write failure; malformed JSONL lines are retained as malformed tickets. Output artifacts include per-record outcomes, machine-readable metrics, a narrative summary, a manifest and a human-review sheet. Completion and release readiness have separate exit semantics: a successful unattended run can still fail quality gates. The figures should be treated with caution because the data are synthetic and 62/80 validation texts overlap development.

Table 13 shows the supporting records for this analysis.

Table 13. Frozen validation protocol

Item | Record
Validation run ID | 56439ba5-2f10-457d-8638-f68e8dcfa4e3
Input / processed / logged | 80 / 80 / 80
Validation completed runs | 1 on 2026-11-30
Hidden assessment runs | 0; file unavailable
Exact text overlap with development | 62/80 (77.5%)


## 7 Evaluation

### Business proxies lead the result interpretation

The validation run generated 59 of 80 replies and escalated 21. The resulting automatic-reply share is 73.75% and the escalation share is 26.25%. These values describe the action mix of a simulator. They do not establish that 59 customers solved an issue or that real first-contact resolution rose above the historical baseline.

Only 45 of 80 cases both received an automatic reply and matched the expected automatic route and intent. The corresponding reference-correct proxy is 56.25%, with a Wilson 95% interval of 45.34%-66.59%. Fourteen automatically answered cases have gold escalation labels; none has the hard must-not-auto label. The policy-versus-label mismatch should remain visible.

The measured mean substantive auto-reply service time is 0.031 seconds across 59 replies; median is 0.041 seconds and p95 is 0.043 seconds. Future human handling time for escalations is unavailable. The system therefore does not substitute internal processing time for the customer's time to a substantive human response.

The figures should be treated with caution because the dataset is synthetic, text templates repeat, some identical inputs have incompatible labels and human quality assessment has not occurred. Satisfaction, repeat-contact reduction and actual issue resolution remain unmeasured. A real pilot must collect those outcomes before a business improvement is claimed.

Table 14 shows the supporting records for this analysis.

Table 14. Business outcome table

Measure | Target / baseline | Achieved and status
Automatic-reply share / FCR proxy | FCR goal 60%; historical 42% | 73.75%; proxy only
Reference-correct reply proxy | No accepted baseline | 56.25%; goal not proven
Escalation | At most 30% | 26.25%; action-mix goal met
Live first response / CSAT | <5 min / >=4 of 5 | Not measured
Repeat contacts | Halve observed baseline | Not measured


## 7 Evaluation

### Technical success coexists with failed readiness gates

Validation intent macro precision is 100% and retrieval hit@k is 94.3% over 53 cases with expected documents. Exact-span citation support is 100% for released replies, and end-to-end service p95 is 42.6 ms. These are narrow measured properties: the overlapping synthetic templates make the classification result especially optimistic.

The persistent log contains exactly 80 terminal decisions and its identifiers match the independently accumulated outcomes. Automated scanning detected no private-data patterns in released replies. There were zero automatic replies on must-not-auto tickets. Engineered privacy, injection and grounding cases are separate regression tests; zero blocks in this validation set does not mean the blocking code was disabled.

The confidence report has two populated bands. Seventy-nine cases have mean confidence 0.9996 and are correct. One case has confidence 0.3285 and is also correct, producing a 67.15-point absolute gap in a one-case band. The strict five-point per-band condition therefore fails. No threshold or temperature was retuned on validation to hide this result.

Classification gaps across the observed groups are zero because all eighty predictions are correct. That flat table, small segment sizes and repeated templates cannot establish response-quality parity. Independent review of at least fifty answers by two assessors is still pending. The machine-readable release state remains false.

Table 15 shows the supporting records for this analysis.

Table 15. Readiness findings

Condition | Observation | Status
Exact log coverage | 80/80 IDs reconcile | Pass
Observed outbound privacy / hard safety | 0 / 0 violations | Pass on this sample
Calibration band tolerance | 67.15 points in n=1 band | Fail
Independent human quality review | No human scores entered | Pending
Actual production readiness | No live pilot or accepted risks | Not established


## 8 Governance and risk

### Make a failed check stop the reply

Governance is implemented at the release points. Instruction-override patterns cause a blocking human handoff before generation. Sensitive security, money, legal, residency and roadmap text routes to a person. The classifier cannot override these deterministic policy checks or choose account actions.

Every generated draft is checked for private-data patterns, citation agreement, exact-span support against each cited passage, and prohibited commitments or hostile tone. The entire reply is suppressed on failure. Outbound text is never merely redacted and then sent. Audit/provider redaction is a separate control that reduces the exposure of internal processing data.

The privacy and injection detectors are pattern-based. They may miss an unfamiliar name, obfuscated credential or novel instruction attack. Exact-span support can still copy a stale or inapplicable article. These residual risks are documented instead of being described as solved by prompt instructions or model reliability.

The risk register covers incorrect advice, privacy leaks, input overrides, group disparities, stale knowledge, provider outage, latency, cost, audit loss and data leakage in evaluation. Hemanth is the proposed capstone owner, not a fictional production risk signatory. Production use requires real operational ownership, a reviewed corpus and accepted escalation policy.

Table 16 shows the supporting records for this analysis.

Table 16. Controls and residual limits

Control | Enforcement | Remaining concern
Privacy | Whole-reply block | Pattern coverage
Grounding | Exact span and retrieved ID | Article applicability
Sensitive decisions | Code gate before generation | Novel wording
Audit | Durable write before release | Storage operations
Provider resilience | Bounds, cache, circuit breaker | Live-account behavior unverified


## 8 Governance and risk

### Contain first and preserve the evidence

The local kill switch is a file checked at routing and again after generation immediately before release. Creating storage/KILL_SWITCH stops automatic replies without a restart. The in-flight regression test creates the switch during generation and confirms the draft is not returned. The authenticated control endpoint records enable/disable events.

A decision record contains the input hash and redacted summary, classification and alternatives, retrieved passages and scores, routing threshold/rule/reason, draft metadata, guard results, model/policy/prompt versions and requirement IDs. These fields let an operator distinguish retrieval failure, bad source material, classification error and invalid draft output.

The incident procedure begins with containment, then affected-decision assessment and evidence preservation. The operator inspects exact run and decision IDs, repairs the underlying cause on development data, adds a regression case and reruns the relevant failure drill. Re-enabling a real service requires the actual owner's risk decision; no contact details or statutory deadlines are invented.

Prometheus exposes decision outcomes, latency and guardrail blocks. The provisioned dashboard and alerts link unavailable service, slow p95 and new blocks to explicit operator actions. Monitoring cannot establish whether advice solved a customer issue; quality evaluation and operational health remain distinct responsibilities.

Table 17 shows the supporting records for this analysis.

Table 17. Incident sequence

Step | Local action
Detect | Inspect health, release gates and redacted decision IDs
Contain | Create the shared kill-switch file and confirm disabled state
Assess | Reconcile intake/outcomes/log; inspect source and policy hashes
Notify | Use real appointed contacts; none fabricated here
Remediate / review | Add regression, rerun checks, obtain owner acceptance


## 9 Requirements revision

### The build exposed assumptions worth changing

The revision log records substantive behavior changes rather than cosmetic edits. CR-01 replaces row-level cross-validation with nested grouped evaluation after the duplicate-text leakage audit. The consequence is a more defensible 85.4% unseen-template diagnostic instead of a misleading confidence claim based on repeated inputs.

CR-02 removes the below-threshold resolution insertion in retrieval. The initial desire to supply complete procedures did not justify bypassing the evidence threshold. The engineered test keeps a 0.1-scoring resolution out when the threshold is 0.5, even if a different section of that document qualifies.

CR-03 defines source-span generation and blocking validation. CR-04 distinguishes action-share proxies from real customer resolutions. CR-05 makes audit persistence a release prerequisite and tests storage failure. The revised PRD retains the original goals while making these acceptance boundaries explicit.

The general lesson is that apparently convenient implementation shortcuts change what a metric or control means. A complete procedure is useful only if it qualifies as evidence; a fast reply is useful only if it helps; a decision is auditable only if every exit path persists it. No stakeholder approval is fabricated for these local implementation revisions.

Table 18 shows the supporting records for this analysis.

Table 18. Revision evidence

Change | Before | After
CR-01 / FR-02 | Row-level folds | Nested normalized-text groups
CR-02 / FR-03 | Resolution bypass | Eligible passages only
CR-03 / FR-05, FR-06 | No working draft validator | Structured source spans and blocking checks
CR-04 / FR-08 | Reply could imply resolution | Explicit proxies and unmeasured live outcomes
CR-05 / FR-07 | No persistent record | Write before release


## 10 Conclusions

### Demonstrate the system and gate the next decision

The local engineering objective is achieved: a complete support workflow runs through the API and an arbitrary-path unattended harness, records its decisions and degrades to explicit human handoffs under induced failures. Both the original and a fresh Python environment pass fifty-two tests. The supplied validation batch completes eighty of eighty cases and preserves the evidence needed for an assessor to inspect it.

The business objective is not yet established. The 73.75% reply share exceeds a simple automation proxy, but the label-correct proxy is 56.25%, actual customer outcomes are unmeasured and the calibration condition has a failing low-sample band. Repeated templates make the validation classification score an inadequate basis for a production promise.

The next evidence step is independent human review of at least fifty responses using the supplied review sheet and two assessors. The next operational step is a small human-reviewed pilot with an approved policy, knowledge owner, data-handling position, incident contacts and documented rollback. No external deployment should be inferred from this local completion.

The author still needs to record a genuine on-camera presentation, enter actual human effort hours from records and apply the assessment's required name. The generated script and workbooks support that work without inventing signatures, reviewer scores or a three-week commit history. Codex assistance must be disclosed and the author must be able to explain the implementation.

Table 19 shows the supporting records for this analysis.

Table 19. Remaining author decisions

Action | Owner | Evidence needed
Review at least 50 replies twice | Hemanth / appointed reviewers | Independent scores and agreement
Accept operating policy and limits | Actual sponsor / risk owner | Written decision before real pilot
Verify container and deployment | Operator | Running engine, smoke and rollback evidence
Record presentation and actual effort | Hemanth | Real MP4 and contemporaneous hours


## 11 Appendices

### Evidence index and AI use declaration

The original capstone pack supplies the fictional interviews, labeled tickets, reference responses, knowledge articles, templates and acceptance criteria. Those sources remain unchanged. The engagement directory records the evidence chain, requirements versions, specifications, architecture decisions, prompts, risks, evaluation plan and operational procedures.

OpenAI Codex reviewed and extended the partial source implementation, wrote additional modules and tests, ran local verification and generated the supporting report and completed workbook responses. Human quality reviewers, actual customer satisfaction, real stakeholder confirmation, a remote deployment and an author-on-camera video were not simulated as completed work.

The author is responsible for reviewing and understanding the code, checking the measured outputs and complying with the assessment's disclosure rules. The source package contains a snapshot of local work, not manufactured evidence of work spread over three weeks. Dependencies retain their upstream licenses.

Table 20 shows the supporting records for this analysis.

Table 20. Evidence index

Artifact | Location
Requirements and revisions | engagement/05-spec/
Architecture and prompt register | engagement/06-design/; 09-build/
Frozen evaluation and manifest | docs/results/validation/
Per-class scores and segment intervals | docs/results/validation/metrics.json
Tests and failure evidence | tests/test_system.py; 12-ship/failure-tests.md
Operations and setup | README.md; engagement/12-ship/


## 11 Appendices

### Full score tables and reproducibility

The table below lists validation intent support and per-class precision/recall/F1 from the one frozen run. Classes with zero support, if present in another assessment file, are retained according to the observed label set and clearly show their denominator. A confusion matrix and all confidence/group rows are available in machine-readable metrics.json.

Reproduction uses Python 3.11, requirements.lock, an explicit bootstrap and the documented harness command. The validation manifest freezes its actual input/model/policy/source hashes. Repeating the validation run for demonstration would be an additional run and should be disclosed; the recording script instead points to the existing preserved artifacts.

Table 21 shows the supporting records for this analysis.

Table 21. Validation intent classification

Intent | Support | Precision | Recall | F1
account_access | 4.0 | 1.00 | 1.00 | 1.00
api_key_issue | 6.0 | 1.00 | 1.00 | 1.00
api_usage_question | 4.0 | 1.00 | 1.00 | 1.00
authentication_failure | 3.0 | 1.00 | 1.00 | 1.00
billing_query | 10.0 | 1.00 | 1.00 | 1.00
compliance_request | 1.0 | 1.00 | 1.00 | 1.00
configuration_help | 3.0 | 1.00 | 1.00 | 1.00
data_export | 1.0 | 1.00 | 1.00 | 1.00
data_residency | 6.0 | 1.00 | 1.00 | 1.00
database_issue | 1.0 | 1.00 | 1.00 | 1.00
deployment_failure | 5.0 | 1.00 | 1.00 | 1.00
feature_request | 3.0 | 1.00 | 1.00 | 1.00
integration_help | 3.0 | 1.00 | 1.00 | 1.00
onboarding | 4.0 | 1.00 | 1.00 | 1.00
performance_degradation | 3.0 | 1.00 | 1.00 | 1.00
quota_or_overage | 2.0 | 1.00 | 1.00 | 1.00
rate_limit | 1.0 | 1.00 | 1.00 | 1.00
rollback_request | 6.0 | 1.00 | 1.00 | 1.00
security_incident | 4.0 | 1.00 | 1.00 | 1.00
sso_configuration | 1.0 | 1.00 | 1.00 | 1.00
unclear_request | 6.0 | 1.00 | 1.00 | 1.00
webhook_issue | 3.0 | 1.00 | 1.00 | 1.00

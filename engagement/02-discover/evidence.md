# Discovery evidence

Analysis date: 2026-11-30. These are supplied fictional interviews, not new interviews conducted by the author.

| ID | Source | Evidence and consequence |
|---|---|---|
| E-01 | Stakeholder_Interviews.docx interview 1 Marcus Adeyemi | Wrong answers and additional agent work are unacceptable; first-contact resolution matters more than a fast acknowledgment. |
| E-02 | Interview 2 Sofia Restrepo | Repeated questions, poor search and private answer files consume effort; a draft plus a relevant page helps. |
| E-03 | Interview 3 Daniel Okonkwo | Escalations lack context; security, contractual commitments and data-location decisions need a human. |
| E-04 | Interview 4 Ines Varga | 29 maintained articles are safer than unreviewed snippets; exact-title search misses customer vocabulary. |
| E-05 | Interview 5 Ravi Menon | Disclose automation, attach evidence, and inspect quality gaps between tiers. |
| E-06 | data-profile.json; development_tickets.json | 357/500 tickets are answerable from documentation; 311/500 are labeled auto-response eligible; these are different quantities. |
| E-07 | Build Specification A1–A12 | Clean setup, four channels, classification, retrieval, deterministic routing, citations, blocking guardrails, persistent logging, unattended harness, metrics, failure handling and tests are required. |
| E-08 | Development profile and src/classify.py | 500 records contain 216 unique raw bodies; repeated normalized texts must stay in the same cross-validation fold. |
| F-01 | E-01, E-02, E-03, E-04, E-06 | The core problem is reliable access to existing knowledge and useful handoffs, rather than lack of a chat interface. |

## Triangulation and limits

Sofia's claim that most questions repeat is consistent with the 71.4% documentation-answerable label, but repetition and answerability are not identical. Daniel's claim about answerable escalations is tested by the `answerable_escalated` count in data-profile.json. Ines and Sofia agree that search, rather than poor prose, is the problem; corpus size is 29. These are not fabricated disagreements: the transcripts provide different perspectives, not three strictly contradictory numeric propositions.

The profile compares satisfaction, historical resolution and answerability by fluency and tier. Sofia's segment claim must be checked against those measured historical means, not assumed true. Historical resolution time is not first-response time. The pack's brief quotes several inconsistent business targets; the Evaluation Framework is the reporting reference and both are retained in the PRD.

No real customer outcomes, new stakeholder confirmations or human response-quality reviews have been collected. Identical text sometimes has different answerability, urgency and routing labels; this limits attainable text-only routing accuracy.

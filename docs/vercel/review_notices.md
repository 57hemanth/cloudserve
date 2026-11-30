# Specialist-review display correction — 2026-11-30

The previous detail page used `handoff.summary` as a fallback when no released answer existed. That summary is the original ticket text, so an escalation repeated the question under Response.

Runtime revision `d21c826`, deployment `dpl_Dx3cC8LfcVsXZK8H4w9xtLLcyD85`, is live at https://cloudserve-delta.vercel.app. Escalations now show a Review status heading, a clear rule-appropriate notice and Copy review summary. The original message remains in its own section. Technical routing reasons remain visible in the decision trace. Approved answers retain their original content and Copy response action. No routing threshold, model, stored audit decision or human-review record was changed.

Browser regression checks covered eight synthetic escalation states, including low confidence, unsupported calibration, sensitive requests, no evidence, paused automation, blocked instructions and provider-failure fallback. They verified that the question is never used as the answer, source claims match evidence availability, clipboard content is the notice, and approved replies remain intact. These synthetic responses were browser-only fixtures, not evaluation results.

An actual hosted request using the reported 429 question escalated before Gemini drafting, displayed a review notice, showed the question exactly once, copied the correct summary and retained the same saved outcome after refresh. Evidence files omit private access keys. Existing private ticket pages receive the corrected display when refreshed.

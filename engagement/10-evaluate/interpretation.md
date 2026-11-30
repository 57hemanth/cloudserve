# Evaluation interpretation

Frozen validation run 56439ba5-2f10-457d-8638-f68e8dcfa4e3, 2026-11-30, 80 synthetic supplied tickets, one completed validation run. No hidden set was available. The 59/80 automatic-reply share is 73.75%, while the label-correct automatic-response proxy is 45/80 (56.25%, 95% Wilson interval 45.34%-66.59%). The difference matters: generated replies are not demonstrated customer resolutions. Fourteen automatically answered cases carry expected escalation labels, despite no must-not-auto violations. Identical text can carry incompatible routing labels, so this needs policy and human review rather than tuning to this validation set.

Intent macro precision is 100% on these 80 cases, but 62/80 normalized texts exactly overlap development. Grouped nested out-of-fold development accuracy is 85.4% and is the more useful unseen-template diagnostic. Urgency OOF accuracy is 45.6%, near its 45.2% majority baseline; it should not be treated as reliable incident severity.

The calibration gate fails: one correct case has confidence 0.3285, creating a 67.15-point gap in a band of one. The remaining 79 predictions have mean confidence 0.9996 and are correct. That low-confidence ticket is handled through the confidence gate; a one-item band does not establish population calibration. Human quality review remains pending. No real satisfaction, repeat-contact reduction or live resolution improvement was measured.

The figures above should be treated with caution because the corpus and tickets are synthetic, templates repeat, labels conflict, independent human review has not occurred and local service time excludes future human handling. The recommendation is local educational demonstration only. Do not infer production readiness from the unattended-run gate.

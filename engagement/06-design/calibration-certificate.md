# D-05 Confidence certification

Serves FR-02, FR-04 and NFR-02. Compare calibrators only on grouped development folds. Existing temperature scaling has lower development ECE (0.0425058) than isotonic (0.0721994) and sigmoid (0.1845292), so retain it. The comparisons and protocol are recorded in docs/verification-round2/calibration_comparison.json.

For automatic routing, require at least thirty development OOF observations in a confidence band, empirical absolute gap <=0.05, and its Wilson 95% accuracy interval within the mean stated confidence +/-0.05. Only [0.9,1.0] qualifies; threshold is 0.90. Code rejects uncertified confidence ranges. Tests exercise insufficient support and both routing branches.

This is a conservative local automation control, not proof of calibration in every possible input range. The n=1 low-score validation band still fails the original strict all-band condition. That case escalates, no validation labels are used to fit a repair, and production acceptance still needs independent data and human risk ownership. All original scores and both validation runs remain visible.

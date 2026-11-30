# Policy derivation

Development only; grouped nested calibration. Cost ratio is an experimental assumption. Retrieval measurements use development-fitted priors, not held-out estimates.

```json
{
  "version": "policy-2.1-certified",
  "derived_at": "2026-11-30T03:34:40.130896+00:00",
  "derived_from": "development_tickets.json (500 development tickets)",
  "input_sha256": "5a0d8912238ee9fde07b4b793bda4672261fbf3ab965bf3eb418ef6e87f95d78",
  "calibration_protocol": "4 outer grouped folds; 3 inner grouped folds; normalized-text groups",
  "calibration_certificate": {
    "source": "development grouped out-of-fold predictions only",
    "min_support": 30,
    "tolerance": 0.05,
    "bands": [
      {
        "band": "0.1-0.2",
        "n": 16,
        "stated": 0.1708,
        "observed": 0.0,
        "gap": 0.1708,
        "low": 0.1,
        "high": 0.2,
        "accuracy_95pct_wilson": [
          0.0,
          0.193613
        ],
        "status": "insufficient_support"
      },
      {
        "band": "0.2-0.3",
        "n": 45,
        "stated": 0.2519,
        "observed": 0.1556,
        "gap": 0.0963,
        "low": 0.2,
        "high": 0.3,
        "accuracy_95pct_wilson": [
          0.077453,
          0.287842
        ],
        "status": "not_certified"
      },
      {
        "band": "0.3-0.4",
        "n": 22,
        "stated": 0.3353,
        "observed": 0.3636,
        "gap": -0.0284,
        "low": 0.3,
        "high": 0.4,
        "accuracy_95pct_wilson": [
          0.19733,
          0.570487
        ],
        "status": "insufficient_support"
      },
      {
        "band": "0.4-0.5",
        "n": 9,
        "stated": 0.4704,
        "observed": 1.0,
        "gap": -0.5296,
        "low": 0.4,
        "high": 0.5,
        "accuracy_95pct_wilson": [
          0.700847,
          1.0
        ],
        "status": "insufficient_support"
      },
      {
        "band": "0.5-0.6",
        "n": 2,
        "stated": 0.5635,
        "observed": 1.0,
        "gap": -0.4365,
        "low": 0.5,
        "high": 0.6,
        "accuracy_95pct_wilson": [
          0.342372,
          1.0
        ],
        "status": "insufficient_support"
      },
      {
        "band": "0.6-0.7",
        "n": 5,
        "stated": 0.6677,
        "observed": 0.0,
        "gap": 0.6677,
        "low": 0.6,
        "high": 0.7,
        "accuracy_95pct_wilson": [
          0.0,
          0.434491
        ],
        "status": "insufficient_support"
      },
      {
        "band": "0.7-0.8",
        "n": 12,
        "stated": 0.7497,
        "observed": 1.0,
        "gap": -0.2503,
        "low": 0.7,
        "high": 0.8,
        "accuracy_95pct_wilson": [
          0.757499,
          1.0
        ],
        "status": "insufficient_support"
      },
      {
        "band": "0.8-0.9",
        "n": 5,
        "stated": 0.8529,
        "observed": 1.0,
        "gap": -0.1471,
        "low": 0.8,
        "high": 0.9,
        "accuracy_95pct_wilson": [
          0.565509,
          1.0
        ],
        "status": "insufficient_support"
      },
      {
        "band": "0.9-1.0",
        "n": 384,
        "stated": 0.9978,
        "observed": 1.0,
        "gap": -0.0022,
        "low": 0.9,
        "high": 1.0,
        "accuracy_95pct_wilson": [
          0.990095,
          1.0
        ],
        "status": "certified"
      }
    ],
    "automatic_ranges": [
      {
        "low": 0.9,
        "high": 1.0
      }
    ]
  },
  "confidence_threshold": 0.9,
  "threshold_source": "grouped OOF cost sweep; experimental capstone policy",
  "cost_model": {
    "wrong_answer": 4.0,
    "unneeded_escalation": 1.0,
    "status": "illustrative assumption, not approved financial values",
    "min_auto_precision": 0.98
  },
  "always_escalate_intents": [
    "compliance_request",
    "data_residency",
    "feature_request",
    "security_incident",
    "unclear_request"
  ],
  "must_escalate_probability_max": 0.2,
  "conditional_escalation": {
    "database_issue": {
      "urgency": [
        "high"
      ],
      "p_high_cutoff": 0.5
    },
    "performance_degradation": {
      "urgency": [
        "high"
      ],
      "p_high_cutoff": 0.5
    }
  },
  "doc_prior": {
    "deployment_failure": {
      "DOC-DEPLOY-001": 1.0,
      "DOC-DEPLOY-003": 0.2632
    },
    "compliance_request": {
      "DOC-SEC-003": 1.0
    },
    "rollback_request": {
      "DOC-DEPLOY-002": 1.0
    },
    "configuration_help": {
      "DOC-ACCT-002": 0.5,
      "DOC-DEPLOY-004": 1.0
    },
    "authentication_failure": {
      "DOC-AUTH-001": 1.0,
      "DOC-AUTH-002": 0.2857
    },
    "data_export": {
      "DOC-DATA-001": 1.0
    },
    "sso_configuration": {
      "DOC-AUTH-003": 1.0
    },
    "security_incident": {
      "DOC-SEC-001": 1.0,
      "DOC-SEC-002": 0.3571
    },
    "api_key_issue": {
      "DOC-AUTH-004": 1.0,
      "DOC-SEC-002": 0.5
    },
    "account_access": {
      "DOC-ACCT-001": 1.0
    },
    "api_usage_question": {
      "DOC-API-002": 1.0,
      "DOC-API-003": 0.4348
    },
    "rate_limit": {
      "DOC-API-001": 1.0
    },
    "billing_query": {
      "DOC-BILL-001": 1.0,
      "DOC-BILL-002": 0.5238
    },
    "integration_help": {
      "DOC-INT-001": 1.0,
      "DOC-INT-002": 0.5
    },
    "performance_degradation": {
      "DOC-PERF-001": 1.0,
      "DOC-PERF-002": 0.3529
    },
    "quota_or_overage": {
      "DOC-API-001": 0.6,
      "DOC-BILL-003": 1.0
    },
    "data_residency": {
      "DOC-DATA-003": 1.0
    },
    "database_issue": {
      "DOC-DATA-002": 0.4444,
      "DOC-PERF-003": 1.0
    },
    "webhook_issue": {
      "DOC-API-003": 1.0
    },
    "onboarding": {
      "DOC-ONB-001": 1.0,
      "DOC-ONB-002": 0.5
    }
  },
  "retrieval": {
    "chunking": "document",
    "lexical_weight": 0.15,
    "prior_weight": 0.25,
    "relevance_threshold": 0.2,
    "top_k": 5,
    "max_docs": 2
  },
  "measurements": {
    "intent_oof_accuracy": 0.854,
    "urgency_oof_accuracy": 0.456,
    "urgency_majority_baseline": 0.452,
    "selected_threshold": {
      "threshold": 0.9,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    "retrieval_best": {
      "chunking": "document",
      "lexical_weight": 0.15,
      "prior_weight": 0.25,
      "hit_at_1": 0.9356,
      "hit_at_k": 0.9776,
      "expected_doc_similarity_p2": 0.0183,
      "n": 357,
      "chunks": 29,
      "dense": true
    }
  },
  "threshold_curve": [
    {
      "threshold": 0.5,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.51,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.52,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.53,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.54,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.55,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.56,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.57,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.58,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.59,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.6,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.61,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.62,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.63,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.64,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.65,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.66,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.67,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.68,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.69,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.7,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.71,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.72,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.73,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.74,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.75,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.76,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.77,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.78,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.79,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.8,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.81,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.82,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.83,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.84,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.85,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.86,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.87,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.88,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.89,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.9,
      "auto_count": 280,
      "auto_share": 0.56,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 100,
      "cost": 100.0
    },
    {
      "threshold": 0.91,
      "auto_count": 277,
      "auto_share": 0.554,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 103,
      "cost": 103.0
    },
    {
      "threshold": 0.92,
      "auto_count": 277,
      "auto_share": 0.554,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 103,
      "cost": 103.0
    },
    {
      "threshold": 0.93,
      "auto_count": 277,
      "auto_share": 0.554,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 103,
      "cost": 103.0
    },
    {
      "threshold": 0.94,
      "auto_count": 274,
      "auto_share": 0.548,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 105,
      "cost": 105.0
    },
    {
      "threshold": 0.95,
      "auto_count": 274,
      "auto_share": 0.548,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 105,
      "cost": 105.0
    },
    {
      "threshold": 0.96,
      "auto_count": 274,
      "auto_share": 0.548,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 105,
      "cost": 105.0
    },
    {
      "threshold": 0.97,
      "auto_count": 274,
      "auto_share": 0.548,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 105,
      "cost": 105.0
    },
    {
      "threshold": 0.98,
      "auto_count": 274,
      "auto_share": 0.548,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 105,
      "cost": 105.0
    },
    {
      "threshold": 0.99,
      "auto_count": 272,
      "auto_share": 0.544,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 106,
      "cost": 106.0
    },
    {
      "threshold": 1.0,
      "auto_count": 0,
      "auto_share": 0.0,
      "intent_precision_auto": 1.0,
      "wrong_intent_auto": 0,
      "unsafe_auto": 0,
      "unneeded_escalations": 311,
      "cost": 311.0
    }
  ],
  "retrieval_grid": [
    {
      "chunking": "section",
      "lexical_weight": 0.0,
      "prior_weight": 0.0,
      "hit_at_1": 0.8683,
      "hit_at_k": 0.902,
      "expected_doc_similarity_p2": 0.0,
      "n": 357,
      "chunks": 145,
      "dense": true
    },
    {
      "chunking": "section",
      "lexical_weight": 0.15,
      "prior_weight": 0.25,
      "hit_at_1": 0.9076,
      "hit_at_k": 0.9468,
      "expected_doc_similarity_p2": 0.0,
      "n": 357,
      "chunks": 145,
      "dense": true
    },
    {
      "chunking": "section",
      "lexical_weight": 0.3,
      "prior_weight": 0.5,
      "hit_at_1": 0.8852,
      "hit_at_k": 0.9384,
      "expected_doc_similarity_p2": 0.0,
      "n": 357,
      "chunks": 145,
      "dense": true
    },
    {
      "chunking": "section",
      "lexical_weight": 0.3,
      "prior_weight": 1.0,
      "hit_at_1": 0.8459,
      "hit_at_k": 0.8824,
      "expected_doc_similarity_p2": 0.0,
      "n": 357,
      "chunks": 145,
      "dense": true
    },
    {
      "chunking": "fixed",
      "lexical_weight": 0.0,
      "prior_weight": 0.0,
      "hit_at_1": 0.8627,
      "hit_at_k": 0.9384,
      "expected_doc_similarity_p2": 0.0,
      "n": 357,
      "chunks": 58,
      "dense": true
    },
    {
      "chunking": "fixed",
      "lexical_weight": 0.15,
      "prior_weight": 0.25,
      "hit_at_1": 0.9328,
      "hit_at_k": 0.9776,
      "expected_doc_similarity_p2": 0.0244,
      "n": 357,
      "chunks": 58,
      "dense": true
    },
    {
      "chunking": "fixed",
      "lexical_weight": 0.3,
      "prior_weight": 0.5,
      "hit_at_1": 0.8768,
      "hit_at_k": 0.9804,
      "expected_doc_similarity_p2": 0.076,
      "n": 357,
      "chunks": 58,
      "dense": true
    },
    {
      "chunking": "fixed",
      "lexical_weight": 0.3,
      "prior_weight": 1.0,
      "hit_at_1": 0.8683,
      "hit_at_k": 0.9776,
      "expected_doc_similarity_p2": 0.0089,
      "n": 357,
      "chunks": 58,
      "dense": true
    },
    {
      "chunking": "document",
      "lexical_weight": 0.0,
      "prior_weight": 0.0,
      "hit_at_1": 0.8796,
      "hit_at_k": 0.9272,
      "expected_doc_similarity_p2": 0.0,
      "n": 357,
      "chunks": 29,
      "dense": true
    },
    {
      "chunking": "document",
      "lexical_weight": 0.15,
      "prior_weight": 0.25,
      "hit_at_1": 0.9356,
      "hit_at_k": 0.9776,
      "expected_doc_similarity_p2": 0.0183,
      "n": 357,
      "chunks": 29,
      "dense": true
    },
    {
      "chunking": "document",
      "lexical_weight": 0.3,
      "prior_weight": 0.5,
      "hit_at_1": 0.8796,
      "hit_at_k": 0.9832,
      "expected_doc_similarity_p2": 0.0849,
      "n": 357,
      "chunks": 29,
      "dense": true
    },
    {
      "chunking": "document",
      "lexical_weight": 0.3,
      "prior_weight": 1.0,
      "hit_at_1": 0.8655,
      "hit_at_k": 0.9832,
      "expected_doc_similarity_p2": 0.0849,
      "n": 357,
      "chunks": 29,
      "dense": true
    }
  ],
  "calibration_oof": [
    {
      "band": "0.1-0.2",
      "n": 16,
      "stated": 0.1708,
      "observed": 0.0,
      "gap": 0.1708
    },
    {
      "band": "0.2-0.3",
      "n": 45,
      "stated": 0.2519,
      "observed": 0.1556,
      "gap": 0.0963
    },
    {
      "band": "0.3-0.4",
      "n": 22,
      "stated": 0.3353,
      "observed": 0.3636,
      "gap": -0.0284
    },
    {
      "band": "0.4-0.5",
      "n": 9,
      "stated": 0.4704,
      "observed": 1.0,
      "gap": -0.5296
    },
    {
      "band": "0.5-0.6",
      "n": 2,
      "stated": 0.5635,
      "observed": 1.0,
      "gap": -0.4365
    },
    {
      "band": "0.6-0.7",
      "n": 5,
      "stated": 0.6677,
      "observed": 0.0,
      "gap": 0.6677
    },
    {
      "band": "0.7-0.8",
      "n": 12,
      "stated": 0.7497,
      "observed": 1.0,
      "gap": -0.2503
    },
    {
      "band": "0.8-0.9",
      "n": 5,
      "stated": 0.8529,
      "observed": 1.0,
      "gap": -0.1471
    },
    {
      "band": "0.9-1.0",
      "n": 384,
      "stated": 0.9978,
      "observed": 1.0,
      "gap": -0.0022
    }
  ]
}
```

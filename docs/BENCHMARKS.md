# Campus Chanakya — Reproducible Benchmark Report

Generated automatically by `python -m ml.evaluation.benchmark_report` on synthetic evaluation splits.

## F1 — SGPA Regression
| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| prev_sgpa_baseline | 0.3779 | 0.5299 | 0.9457 |
| linear_regression | 0.2142 | 0.29 | 0.9837 |
| random_forest | 0.1969 | 0.2796 | 0.9849 |
| gradient_boosting | 0.191 | 0.2589 | 0.987 |

## F2 — Academic Risk Classification
| Model | High-Risk Recall | Macro F1 |
|---|---:|---:|
| logistic_regression | 0.8662 | 0.8494 |
| random_forest | 0.9789 | 0.9666 |
| gradient_boosting | 0.993 | 0.9661 |

## F3 — Notice Classification (7 Categories)
- Model: `tfidf_linear_svc` (v1.0.0)
- Macro F1: **1.0**

## F5 — Community Moderation (5 Labels)
- Model: `tfidf_ovr_logreg` (v1.0.0)
- Threatening Recall: **1.0**
- Macro F1: **1.0**

# Campus Chanakya — Model Cards & Evaluation Summary

All models below are trained on **explicitly labelled synthetic data** (`is_synthetic=True`) with zero PII and zero sensitive attributes (`sex`, `hostel`). Every model is advisory and paired with a deterministic fallback.

---

## 1. F1 — Student Academic Performance (SGPA Regression)
- **Script:** `ml/academic_prediction/train.py`
- **Split:** Chronological (`semester < max_semester` for train, `semester == max_semester` for test; 1,050 train / 350 test)
- **Metrics (Observed):**
  | Model | MAE | RMSE | R² |
  |---|---:|---:|---:|
  | Previous SGPA (Baseline) | 0.3779 | 0.5299 | 0.9457 |
  | Linear Regression | 0.2142 | 0.2900 | 0.9837 |
  | Random Forest Regressor | 0.1969 | 0.2796 | 0.9849 |
  | **Gradient Boosting Regressor (Selected)** | **0.1910** | **0.2589** | **0.9870** |
- **Explainability:** SHAP `TreeExplainer` with deterministic perturbation fallback (`ml/evaluation/explain.py`).
- **Fallback:** `"insufficient_data"` when no prior results/attendance exist; weighted linear rule if `.pkl` artifact is missing.

---

## 2. F2 — Student Academic Risk Classification
- **Script:** `ml/academic_risk/train.py`
- **Classes:** `Low`, `Medium`, `High`
- **Metrics (Observed on chronological test split, support: Low=128, Medium=80, High=142):**
  | Model | High-Risk Recall | Macro F1 |
  |---|---:|---:|
  | Logistic Regression | 0.8662 | 0.8494 |
  | Random Forest Classifier | 0.9789 | 0.9666 |
  | **Gradient Boosting Classifier (Selected)** | **0.9930** | **0.9661** |
- **Access Control:** Professors only see students enrolled in their own `timetable` classes.
- **Fallback:** Rule-based threshold (`attendance < 65%` or `internal_marks < 18`).

---

## 3. F3 / F4 — Notice Classification & Intelligence
- **Script:** `deep_learning/notice_classification/train.py`
- **Categories (7):** `Examination`, `Placement`, `Internship`, `Scholarship`, `Events`, `Academic Deadlines`, `Administration`
- **Metrics (Observed):** `TF-IDF + Calibrated LinearSVC` achieved **Macro F1 = 1.0000** on the synthetic validation split; optional `distilbert-base-uncased` fine-tuning entrypoint included.
- **Additional Intelligence:** Regex deadline normalization (`YYYY-MM-DD`), urgency scoring (`normal`/`high`/`urgent`), duplicate notice similarity detection, and OCR/PDF extraction (`pypdf` / `EasyOCR` with safe fallback).

---

## 4. F5 — Community Moderation
- **Script:** `deep_learning/community_moderation/train.py`
- **Labels (5):** `toxic`, `harassment`, `hate`, `offensive`, `threatening`
- **Metrics (Observed):** `TF-IDF + OneVsRest LogisticRegression (class_weight="balanced")` achieved **Threatening Recall = 1.0000** and **Macro F1 = 1.0000** on the synthetic validation split.
- **Gating:** High-confidence threats are rejected; uncertain/toxic posts are held in `moderation_reviews` for human admin review.

# Deep Learning-Based Anomaly Detection in Web Application Audit Logs for Personal Data Protection

Research project for the *Deep Learning in Cybersecurity* (DLC) course, Astana IT University, 2026-2027.

**Project status:** research design. The dataset generator and leakage tests exist. Model training, evaluation and results are planned work. There are no measured results yet.

## Research question

At a comparable false-positive rate, how many suspicious sessions of **anomaly types unseen in training** does a sequence autoencoder detect in web application audit logs, compared with a supervised GRU classifier and an Isolation Forest trained on the same data?

*Draft hypothesis (to be confirmed with the instructor in Week 2):* an autoencoder trained only on benign sessions recovers more unseen-type anomalies than the supervised model at the same FPR, but not necessarily more than a well-featured Isolation Forest.

## Threat scenario

A web application stores personal data (customer profiles, documents). Audit logs record who accessed which record through which endpoint. Insider misuse or a compromised account can leak personal data through mass export, record-ID enumeration, off-hours bulk access or privilege abuse. The detector scores each **session** and flags unusual ones for review. See `docs/threat_model.md`.

## How the detector will work

1. **Read audit events.** Each event has timestamp, user, role, endpoint, record ID, status code and response size.
2. **Group into sessions.** Sessions are the unit of labelling and splitting, so no session is ever shared across splits.
3. **Score each session.** Each model produces an anomaly score.
4. **Apply a threshold** chosen on validation data at a fixed FPR budget.
5. **Inspect errors.** Missed anomalies and benign false alarms are analysed per anomaly type.

| Model | Training data | Score used |
|---|---|---|
| Isolation Forest (baseline) | Benign sessions, aggregated features | Isolation depth |
| Logistic regression (baseline) | Labelled sessions, aggregated features | Predicted probability |
| LSTM/GRU autoencoder | Benign sessions, event sequences | Reconstruction error |
| GRU classifier | Labelled benign + seen anomaly types | Predicted probability |
| Compact Transformer (optional) | Benign sessions, event sequences | Reconstruction error |

## Data

Only synthetic data is used (course privacy policy: open, anonymised or synthetic data only). `src/data/generate_logs.py` produces `events.csv` and `sessions.csv` with four injected anomaly types. All generator parameters are assumptions and are documented in `data/README.md`. Real public HTTP logs (for example CSIC 2010) may be used only as a distribution-shift check, if the licence permits.

| Split | Rule | Purpose |
|---|---|---|
| Train | First 60% of sessions by start time | Fit models |
| Validation | Next 20% | Select hyperparameters and thresholds |
| Test | Last 20% | Final frozen evaluation |

One anomaly type (default `enumeration`, see `configs/config.yaml`) is removed from train and validation so it appears only in test.

## Evaluation

PR-AUC, F1, precision, recall and observed FPR on the test set, plus training and inference cost. Neural comparisons use at least three random seeds. Planned ablation: one design choice (for example sequence length or the record-ID feature). Planned robustness/shift check: unseen anomaly type plus a changed benign-traffic profile. Error analysis per anomaly type.

## Quick start

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install torch --index-url https://download.pytorch.org/whl/cpu

python src/data/generate_logs.py --out data/raw --seed 42
pytest
```

## Repository structure

```
configs/       experiment settings (seeds, split, metrics)
data/          dataset card; raw/ and processed/ are git-ignored
src/data/      log generator, session splits, leakage checks
src/models/    baselines and neural models (planned)
notebooks/     EDA, baselines, models, error analysis
experiments/   results tables and figures
docs/          model card, threat model, related-work matrix, report
tests/         leakage tests
CONTRIBUTIONS.md   individual contribution statements
```

## Milestones

| Week | Deliverable |
|---|---|
| 2 | Topic and hypothesis approved by instructor |
| 5 | Milestone 1: research question, related-work matrix (6-10 papers), data and split description, baseline results |
| 10 | Milestone 2: main experiments (3 seeds), ablation, robustness evaluation, draft report |
| Final | Defence: reproducible repo, 6-10 page report, model card, 6-8 slides (in English) |

## Documentation provenance

This repository skeleton was drafted with AI assistance (Claude) from the course syllabus and the project topic. It describes a proposed study and contains no experimental results. Use of generative AI is subject to the course policy and must be confirmed with the instructor.

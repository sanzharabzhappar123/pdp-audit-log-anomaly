# Model card (template)

- **Model:** TODO
- **Intended use:** research prototype for session-level anomaly scoring on synthetic audit logs. Not for production use.
- **Training data:** TODO (split, size, anomaly types seen)
- **Evaluation data:** TODO
- **Metrics:** PR-AUC, F1, precision, recall, FPR; mean and std over 3 seeds
- **Threshold:** selected on validation data at FPR = TODO
- **Limitations:** synthetic data; results may not transfer to real systems
- **Ethical and privacy notes:** no real personal data used; monitoring of user behaviour requires legal basis and transparency in real deployments
- **Reproduction:** see README quick start and `configs/config.yaml`

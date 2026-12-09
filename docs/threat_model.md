# Threat model (draft)

## Part 1: threats to the application (what the detector looks for)
Insider misuse or compromised accounts accessing personal data abnormally: mass export, record enumeration, off-hours bulk access, privilege abuse.

## Part 2: threats to the detector (to complete for Week 8-9)
- **Asset:** the anomaly-detection model and its decision threshold.
- **Attacker goal:** evade detection while exfiltrating records (evasion); or degrade the model through contaminated training logs (poisoning).
- **Attacker knowledge:** TODO (black-box / gray-box).
- **Attacker capability:** TODO (bounded perturbation: request rate, pacing, number of records per session).
- **Planned mitigation:** TODO (for example adversarial training or training-data filtering).
- **Metric:** detection rate at fixed FPR before and after the attack, plus clean-data cost of the mitigation.

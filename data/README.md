# Dataset card (draft)

## Source
Synthetic audit logs from `src/data/generate_logs.py`. No real personal data. Record IDs are random integers, not real identifiers.

## Files
- `events.csv`: session_id, timestamp, user_id, role, endpoint, record_id (-1 if none), status, bytes
- `sessions.csv`: session_id, user_id, role, start_time, is_anomaly, anomaly_type

## Anomaly types
| Type | Description |
|---|---|
| mass_export | Many large `/api/export` calls in one session |
| enumeration | Sequential record IDs on `/api/profile/view` at a high rate |
| off_hours | Many random-record accesses between 23:00 and 04:00 |
| privilege_abuse | Non-admin role calling admin or export endpoints, with 403 responses |

## Known limitations (to extend after the audit)
- Behaviour distributions are our assumptions, not measurements of a real system.
- Anomalies are easier to separate than in real traffic, so absolute scores will be optimistic.
- Label and anomaly-type columns must never be used as model inputs.

## TODO for Milestone 1
Per-day session counts, class balance per split, anomaly-type counts per split, duplicate handling.

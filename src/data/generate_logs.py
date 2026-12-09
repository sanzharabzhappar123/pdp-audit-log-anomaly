"""Synthetic web-application audit-log generator (no real personal data).

Produces two CSVs:
  events.csv   one row per audit event (session_id, timestamp, user, role, endpoint, record_id, status, bytes)
  sessions.csv one row per session (session_id, user_id, role, start_time, is_anomaly, anomaly_type)

Anomaly types (session level):
  mass_export        many large /api/export calls
  enumeration        sequential record_id scanning on /api/profile/view
  off_hours          night-time access to many records
  privilege_abuse    non-admin role calling admin endpoints

All parameters are synthetic assumptions and must be documented as such in the report.
"""
import argparse
import numpy as np
import pandas as pd

ROLES = ["clerk", "manager", "support", "admin"]
ENDPOINTS = ["/login", "/api/profile/view", "/api/profile/update", "/api/search",
             "/api/documents/download", "/api/export", "/api/admin/users", "/logout"]
# normal endpoint probabilities per role (excluding /login and /logout, added per session)
ROLE_PROBS = {
    "clerk":   {"/api/profile/view": .55, "/api/profile/update": .20, "/api/search": .20, "/api/documents/download": .05},
    "manager": {"/api/profile/view": .40, "/api/profile/update": .10, "/api/search": .25, "/api/documents/download": .15, "/api/export": .10},
    "support": {"/api/profile/view": .50, "/api/profile/update": .15, "/api/search": .30, "/api/documents/download": .05},
    "admin":   {"/api/profile/view": .30, "/api/search": .20, "/api/export": .10, "/api/admin/users": .30, "/api/profile/update": .10},
}
ANOMALY_TYPES = ["mass_export", "enumeration", "off_hours", "privilege_abuse"]
N_RECORDS = 100_000


def _bytes(rng, endpoint, big=False):
    base = {"/api/export": 200_000, "/api/documents/download": 50_000}.get(endpoint, 2_000)
    mult = rng.uniform(8, 20) if big else 1.0
    return int(rng.lognormal(np.log(base), 0.4) * mult)


def _start_time(rng, day0, days, off_hours=False):
    day = int(rng.integers(0, days))
    if off_hours:
        hour = int(rng.choice([0, 1, 2, 3, 4, 23]))
    else:
        hour = int(np.clip(rng.normal(13, 3), 7, 20)) if rng.random() > 0.03 else int(rng.integers(0, 24))
    return day0 + pd.Timedelta(days=day, hours=hour, minutes=int(rng.integers(0, 60)))


def generate(n_sessions=6000, n_users=300, anomaly_rate=0.04, days=60,
             start_date="2026-01-05", seed=42):
    rng = np.random.default_rng(seed)
    day0 = pd.Timestamp(start_date)
    roles = rng.choice(ROLES, size=n_users, p=[.45, .2, .3, .05])
    working_sets = [rng.integers(0, N_RECORDS, size=25) for _ in range(n_users)]
    ev_rows, ses_rows = [], []

    for sid in range(n_sessions):
        uid = int(rng.integers(0, n_users))
        role = roles[uid]
        atype = rng.choice(ANOMALY_TYPES) if rng.random() < anomaly_rate else None
        t = _start_time(rng, day0, days, off_hours=(atype == "off_hours"))
        ses_rows.append((sid, uid, role, t, int(atype is not None), atype or "normal"))

        n_ev = int(rng.poisson(12)) + 3
        eps = ["/login"]
        recs = [-1]
        probs = ROLE_PROBS[role]
        names, p = list(probs), np.array(list(probs.values()))
        p = p / p.sum()
        if atype is None or atype == "off_hours":
            k = n_ev if atype is None else n_ev * 3
            eps += list(rng.choice(names, size=k, p=p))
            recs += [int(rng.choice(working_sets[uid])) if atype is None else int(rng.integers(0, N_RECORDS))
                     for _ in range(k)]
        elif atype == "mass_export":
            k = n_ev + 20
            eps += ["/api/export"] * k
            recs += [int(rng.integers(0, N_RECORDS)) for _ in range(k)]
        elif atype == "enumeration":
            start = int(rng.integers(0, N_RECORDS - 200))
            k = int(rng.integers(60, 150))
            eps += ["/api/profile/view"] * k
            recs += list(range(start, start + k))
        elif atype == "privilege_abuse":
            k = n_ev + 5
            eps += list(rng.choice(["/api/admin/users", "/api/export", "/api/profile/view"], size=k))
            recs += [int(rng.integers(0, N_RECORDS)) for _ in range(k)]
        eps.append("/logout")
        recs.append(-1)

        ts = t
        for ep, rec in zip(eps, recs):
            ts = ts + pd.Timedelta(seconds=float(rng.exponential(20 if atype != "enumeration" else 1.5)))
            status = 403 if (atype == "privilege_abuse" and ep == "/api/admin/users" and rng.random() < .6) else \
                     (200 if rng.random() > 0.01 else 404)
            ev_rows.append((sid, ts, uid, role, ep, rec, status,
                            _bytes(rng, ep, big=(atype == "mass_export" and ep == "/api/export"))))

    events = pd.DataFrame(ev_rows, columns=["session_id", "timestamp", "user_id", "role",
                                            "endpoint", "record_id", "status", "bytes"])
    sessions = pd.DataFrame(ses_rows, columns=["session_id", "user_id", "role", "start_time",
                                               "is_anomaly", "anomaly_type"])
    return events, sessions


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/raw")
    ap.add_argument("--n_sessions", type=int, default=6000)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    ev, se = generate(n_sessions=a.n_sessions, seed=a.seed)
    ev.to_csv(f"{a.out}/events.csv", index=False)
    se.to_csv(f"{a.out}/sessions.csv", index=False)
    print(f"events: {len(ev)}, sessions: {len(se)}, anomalous sessions: {int(se.is_anomaly.sum())}")

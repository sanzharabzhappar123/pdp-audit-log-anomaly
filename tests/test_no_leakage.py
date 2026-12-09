from src.data.generate_logs import generate
from src.data.splits import temporal_session_split, hide_type_from_training, assert_no_leakage


def test_splits_are_disjoint_and_ordered():
    _, ses = generate(n_sessions=1500, seed=1)
    tr, va, te = temporal_session_split(ses)
    assert_no_leakage(tr, va, te)


def test_unseen_type_only_in_test():
    _, ses = generate(n_sessions=3000, anomaly_rate=0.1, seed=2)
    tr, va, te = temporal_session_split(ses)
    tr, va = hide_type_from_training(tr, va, "enumeration")
    assert "enumeration" not in set(tr.anomaly_type) | set(va.anomaly_type)


def test_events_belong_to_one_session_only():
    ev, ses = generate(n_sessions=500, seed=3)
    assert set(ev.session_id) == set(ses.session_id)

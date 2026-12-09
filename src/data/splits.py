"""Leakage-free splits: whole sessions only, ordered by time."""
import pandas as pd


def temporal_session_split(sessions: pd.DataFrame, train=0.6, val=0.2):
    s = sessions.sort_values("start_time").reset_index(drop=True)
    a, b = int(len(s) * train), int(len(s) * (train + val))
    return s.iloc[:a], s.iloc[a:b], s.iloc[b:]


def hide_type_from_training(train, val, anomaly_type):
    """Drop one anomaly type from train/val so it appears only in test (unseen-attack setting)."""
    return (train[train.anomaly_type != anomaly_type],
            val[val.anomaly_type != anomaly_type])


def assert_no_leakage(train, val, test):
    ids = [set(x.session_id) for x in (train, val, test)]
    assert not (ids[0] & ids[1] or ids[0] & ids[2] or ids[1] & ids[2]), "session overlap between splits"
    assert train.start_time.max() <= val.start_time.min() <= test.start_time.min(), "splits are not temporally ordered"

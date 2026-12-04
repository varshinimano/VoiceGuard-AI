from concurrent.futures import ThreadPoolExecutor
from voiceguard.storage import Repository, DuplicateCallError

def test_primary_key_prevents_double_allocation(tmp_path):
    repo = Repository(tmp_path / "invariant.db")
    record = {"call_id":"ONCE","agent_id":"a","transcript":"x","status":"passed",
              "risk_score":0,"risk_level":"low","safety_score":100,"findings":[]}
    repo.insert_call(record)
    try:
        repo.insert_call(record)
        assert False, "duplicate should be rejected"
    except DuplicateCallError:
        pass
    assert repo.stats()["total_calls"] == 1

def test_concurrent_duplicate_insert_only_one_wins(tmp_path):
    repo = Repository(tmp_path / "concurrent.db")
    record = {"call_id":"RACE","agent_id":"a","transcript":"x","status":"passed",
              "risk_score":0,"risk_level":"low","safety_score":100,"findings":[]}
    def attempt(_):
        try:
            repo.insert_call(record)
            return "inserted"
        except DuplicateCallError:
            return "duplicate"
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(attempt, range(16)))
    assert results.count("inserted") == 1
    assert repo.stats()["total_calls"] == 1

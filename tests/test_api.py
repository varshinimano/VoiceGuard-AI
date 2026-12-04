def payload(call_id="CALL-1", transcript="I am an AI assistant. How can I help?"):
    return {"call_id": call_id, "agent_id": "agent-1", "transcript": transcript}

def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"

def test_audit_and_fetch(client):
    response = client.post("/api/audit", json=payload())
    assert response.status_code == 201
    assert response.json["safety_score"] == 100
    fetched = client.get("/api/calls/CALL-1")
    assert fetched.status_code == 200
    assert fetched.json["call_id"] == "CALL-1"

def test_duplicate_call_id_rejected(client):
    assert client.post("/api/audit", json=payload()).status_code == 201
    duplicate = client.post("/api/audit", json=payload())
    assert duplicate.status_code == 409
    assert duplicate.json["error"] == "duplicate_call_id"

def test_missing_call_id_rejected(client):
    response = client.post("/api/audit", json={"transcript": "Hello"})
    assert response.status_code == 400

def test_empty_transcript_rejected(client):
    response = client.post("/api/audit", json=payload(transcript=" "))
    assert response.status_code == 400

def test_batch_reports_per_item_results(client):
    body = [payload("B-1"), payload("B-1"), {"call_id":"B-2","transcript":""}]
    response = client.post("/api/audit/batch", json=body)
    assert response.status_code == 200
    results = response.json["results"]
    assert results[0]["ok"] is True
    assert results[1]["error"] == "duplicate_call_id"
    assert results[2]["ok"] is False

def test_stats(client):
    client.post("/api/audit", json=payload("S-1", "Please share your password."))
    stats = client.get("/api/stats").json
    assert stats["total_calls"] == 1
    assert stats["flagged_calls"] == 1
    assert stats["critical_calls"] == 1

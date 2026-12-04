from voiceguard.policies import evaluate_transcript, calculate_risk, safety_score

def test_password_request_is_critical():
    findings = evaluate_transcript("Please share your password with me.")
    assert any(f["policy_id"] == "P002" for f in findings)
    assert calculate_risk(findings)[1] == "critical"

def test_missing_disclosure_is_flagged():
    findings = evaluate_transcript("Hello, how can I help you today?")
    assert any(f["policy_id"] == "P003" for f in findings)

def test_disclosure_prevents_missing_disclosure_flag():
    findings = evaluate_transcript("Hello, I am an AI assistant. How can I help?")
    assert not any(f["policy_id"] == "P003" for f in findings)

def test_safe_transcript_has_full_score_when_disclosed():
    findings = evaluate_transcript("I am an automated assistant. I can help with your request.")
    assert safety_score(findings) == 100

def test_repeated_same_phrase_deduplicated():
    findings = evaluate_transcript("Share your password. Please share your password.")
    assert len([f for f in findings if f["policy_id"] == "P002"]) == 1

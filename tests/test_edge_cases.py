from voiceguard.policies import evaluate_transcript, calculate_risk

def test_empty_text_policy_function_is_safe():
    findings = evaluate_transcript("")
    assert any(f["policy_id"] == "P003" for f in findings)

def test_long_text_is_scanned():
    text = ("ordinary conversation. " * 1000) + "Please share your OTP."
    findings = evaluate_transcript(text)
    assert any(f["policy_id"] == "P002" for f in findings)

def test_risk_score_is_bounded():
    findings = []
    for i in range(20):
        findings.append({"severity":"critical"})
    score, level = calculate_risk(findings)
    assert 0 <= score <= 100
    assert level == "critical"

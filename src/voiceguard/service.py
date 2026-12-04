from .policies import evaluate_transcript, calculate_risk, safety_score
from .storage import DuplicateCallError

class ValidationError(ValueError):
    pass

class AuditService:
    def __init__(self, repository):
        self.repository = repository

    def audit(self, payload: dict):
        if not isinstance(payload, dict):
            raise ValidationError("Each call must be a JSON object.")
        call_id = str(payload.get("call_id", "")).strip()
        transcript = payload.get("transcript")
        agent_id = str(payload.get("agent_id", "default-agent")).strip()
        if not call_id:
            raise ValidationError("call_id is required.")
        if not isinstance(transcript, str) or not transcript.strip():
            raise ValidationError("transcript must be a non-empty string.")
        if len(call_id) > 128 or len(transcript) > 100_000:
            raise ValidationError("call_id or transcript exceeds the allowed length.")
        findings = evaluate_transcript(transcript, agent_id)
        risk, level = calculate_risk(findings)
        record = {
            "call_id": call_id,
            "customer_id": payload.get("customer_id"),
            "agent_id": agent_id or "default-agent",
            "transcript": transcript,
            "status": "flagged" if findings else "passed",
            "risk_score": risk,
            "risk_level": level,
            "safety_score": safety_score(findings),
            "findings": findings,
        }
        self.repository.insert_call(record)
        return record

    def audit_batch(self, payloads: list[dict]):
        results = []
        for payload in payloads:
            try:
                results.append({"ok": True, "result": self.audit(payload)})
            except DuplicateCallError as exc:
                results.append({"ok": False, "call_id": str(exc), "error": "duplicate_call_id"})
            except ValidationError as exc:
                results.append({"ok": False, "error": str(exc)})
        return results

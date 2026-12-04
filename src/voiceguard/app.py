from flask import Flask, jsonify, request, send_from_directory
from .config import DB_PATH, MAX_BATCH_SIZE
from .storage import Repository, DuplicateCallError
from .service import AuditService, ValidationError
from pathlib import Path

def create_app(db_path=None):
    app = Flask(__name__, static_folder="../static", static_url_path="/static")
    repo = Repository(db_path or DB_PATH)
    service = AuditService(repo)
    app.config["repository"] = repo
    app.config["audit_service"] = service

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "voiceguard-ai", "version": "1.0.0"})

    @app.get("/api/policies")
    def policies():
        from .policies import POLICIES
        return jsonify([{"policy_id": p.policy_id, "name": p.name,
                         "description": p.description, "severity": p.severity}
                        for p in POLICIES])

    @app.post("/api/audit")
    def audit():
        try:
            result = service.audit(request.get_json(silent=True))
            return jsonify(result), 201
        except DuplicateCallError:
            return jsonify({"error": "duplicate_call_id",
                            "message": "This call_id has already been audited."}), 409
        except ValidationError as exc:
            return jsonify({"error": "validation_error", "message": str(exc)}), 400

    @app.post("/api/audit/batch")
    def audit_batch():
        body = request.get_json(silent=True)
        if not isinstance(body, list):
            return jsonify({"error": "request_body_must_be_a_list"}), 400
        if len(body) > MAX_BATCH_SIZE:
            return jsonify({"error": "batch_too_large", "max_batch_size": MAX_BATCH_SIZE}), 413
        return jsonify({"results": service.audit_batch(body)}), 200

    @app.get("/api/calls")
    def calls():
        try:
            limit = min(max(int(request.args.get("limit", 100)), 1), 500)
        except ValueError:
            return jsonify({"error": "limit_must_be_an_integer"}), 400
        return jsonify(repo.list_calls(limit))

    @app.get("/api/calls/<call_id>")
    def call_detail(call_id):
        result = repo.get_call(call_id)
        if not result:
            return jsonify({"error": "call_not_found"}), 404
        return jsonify(result)

    @app.get("/api/stats")
    def stats():
        return jsonify(repo.stats())

    return app

if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=8000)

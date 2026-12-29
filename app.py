import os
from flask import Flask, jsonify, render_template, request
from services.analyzer import analyze_request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify(status="success", message="BriefReady API is working")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send a valid JSON object."), 400

    project_request = data.get("project_request")
    if not isinstance(project_request, str):
        return jsonify(error="Project request must be text."), 400

    project_request = project_request.strip()
    if len(project_request) < 20:
        return jsonify(error="Please enter at least 20 characters."), 400
    if len(project_request) > 10000:
        return jsonify(error="Please keep the request under 10,000 characters."), 400

    return jsonify(status="success", analysis=analyze_request(project_request))


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify(error="Request is too large. Maximum size is 32 KB."), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)

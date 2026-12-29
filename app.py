
from flask import Flask, render_template, request, jsonify
from services.analyzer import analyze_request

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return {
        "status": "success",
        "message": "BriefReady API is working"
    }


@app.route("/api/analyze", methods=["POST"])
def analyze():

    data = request.get_json()

    if not data or "project_request" not in data:
        return jsonify({
            "error": "Project request is required"
        }), 400

    project_request = data["project_request"].strip()

    if len(project_request) < 20:
        return jsonify({
            "error": "Please enter at least 20 characters"
        }), 400

    result = analyze_request(project_request)

    return jsonify({
        "status": "success",
        "analysis": result
    })


if __name__ == "__main__":
    app.run(debug=True)

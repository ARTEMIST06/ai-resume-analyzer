"""Flask web app: paste a resume and a job description, get a match report."""

from flask import Flask, jsonify, render_template, request

from analyzer import analyze

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 512 * 1024  # plenty for pasted text


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    data = request.get_json(silent=True) or {}
    resume = (data.get("resume") or "").strip()
    job = (data.get("job_description") or "").strip()
    if not resume or not job:
        return jsonify(error="Both resume text and job description are required."), 400
    try:
        result = analyze(resume, job)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    return jsonify(result.to_dict())


@app.route("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

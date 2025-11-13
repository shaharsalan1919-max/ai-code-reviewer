from flask import Flask, render_template, request, jsonify
from reviewer import review_code

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", result=None)

@app.route("/review", methods=["POST"])
def review():
    code_text = ""
    if "code" in request.form:
        code_text = request.form["code"]
    if "file" in request.files and request.files["file"].filename != "":
        uploaded = request.files["file"].read().decode("utf-8", errors="ignore")
        if not code_text.strip():
            code_text = uploaded
    if not code_text.strip():
        return render_template("index.html", result={"error": "No code provided."})
    review_result = review_code(code_text)
    return render_template("index.html", result=review_result, code=code_text)

@app.route("/api/review", methods=["POST"])
def api_review():
    payload = request.json or {}
    code_text = payload.get("code", "")
    if not code_text:
        return jsonify({"error": "No code provided"}), 400
    return jsonify(review_code(code_text))

if __name__ == "__main__":
    app.run(debug=True, port=5000)

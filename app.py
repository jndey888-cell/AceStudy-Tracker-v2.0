
import os
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

LOG_FOLDER = "study_logs"

# Create logs folder
os.makedirs(LOG_FOLDER, exist_ok=True)


@app.route("/")
def home():
    today = datetime.now().strftime("%Y-%m-%d")
    filepath = os.path.join(LOG_FOLDER, f"{today}.txt")

    logs = []
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            logs = [line.strip() for line in f if line.strip()]

    return render_template_string(
        """
        <!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>Ace Study Tracker</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 720px;
                    margin: 40px auto;
                    padding: 0 16px;
                    line-height: 1.5;
                }
                h1 {
                    margin-bottom: 8px;
                }
                ul {
                    padding-left: 20px;
                }
                li {
                    margin-bottom: 8px;
                }
                .empty {
                    color: #666;
                }
            </style>
        </head>
        <body>
            <h1>Today's Study Logs</h1>
            <p>Date: {{ today }}</p>
            {% if logs %}
                <ul>
                {% for log in logs %}
                    <li>{{ log }}</li>
                {% endfor %}
                </ul>
            {% else %}
                <p class="empty">No study logs have been added yet today.</p>
            {% endif %}
        </body>
        </html>
        """,
        today=today,
        logs=logs,
    )


# Log Study
@app.route("/log-study", methods=["POST"])
def log_study():

    data = request.json

    subject = data.get("subject")
    topic = data.get("topic", "")
    minutes = data.get("minutes")

    if not subject or not minutes:
        return jsonify({"error": "Missing fields"}), 400

    now = datetime.now()

    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M")

    filename = f"{date_str}.txt"
    filepath = os.path.join(LOG_FOLDER, filename)

    log_line = f"[{time_str}] {subject} - {topic} - {minutes} min\n"

    with open(filepath, "a", encoding="utf-8") as f:
        f.write(log_line)

    return jsonify({
        "status": "logged",
        "file": filename
    })


# Get Monthly Summary
@app.route("/get-summary")
def get_summary():

    total = 0
    entries = []

    for file in sorted(os.listdir(LOG_FOLDER)):

        if not file.endswith(".txt"):
            continue

        path = os.path.join(LOG_FOLDER, file)

        with open(path, "r", encoding="utf-8") as f:

            lines = f.readlines()

            for line in lines:
                try:
                    mins = int(line.split("-")[-1].replace("min", "").strip())
                    total += mins
                    entries.append(line.strip())
                except:
                    pass

    return jsonify({
        "total_minutes": total,
        "all_logs": entries
    })


if __name__ == "__main__":
    app.run()

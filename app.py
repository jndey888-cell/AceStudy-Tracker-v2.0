import os
import json
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)

LOG_FOLDER = "study_logs"
SESSION_FILE = "active_session.json"

os.makedirs(LOG_FOLDER, exist_ok=True)


@app.route("/")
def home():
    return "Ace Study Logger v2.0 Running 🚀"


# Start Study Session
@app.route("/start-study", methods=["POST"])
def start_study():

    data = request.json

    subject = data.get("subject")
    topic = data.get("topic", "")

    if not subject:
        return jsonify({"error": "Subject required"}), 400

    if os.path.exists(SESSION_FILE):
        return jsonify({"error": "Session already running"}), 400

    session = {
        "subject": subject,
        "topic": topic,
        "start_time": datetime.now().isoformat()
    }

    with open(SESSION_FILE, "w") as f:
        json.dump(session, f)

    return jsonify({"status": "started"})

# Log Prompt During Session
@app.route("/log-prompt", methods=["POST"])
def log_prompt():

    if not os.path.exists(SESSION_FILE):
        return jsonify({"error": "No active session"}), 400

    data = request.json
    text = data.get("text")

    if not text:
        return jsonify({"error": "No text"}), 400

    with open(SESSION_FILE, "r") as f:
        session = json.load(f)

    now = datetime.now()

    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M")

    filename = f"{date_str}.txt"
    filepath = os.path.join(LOG_FOLDER, filename)

    line = f"[{time_str}] Prompt: {text}\n"

    with open(filepath, "a", encoding="utf-8") as f:
        f.write(line)

    return jsonify({"status": "prompt_logged"})


# Stop Study Session
@app.route("/stop-study", methods=["POST"])
def stop_study():

    if not os.path.exists(SESSION_FILE):
        return jsonify({"error": "No active session"}), 400

    with open(SESSION_FILE, "r") as f:
        session = json.load(f)

    os.remove(SESSION_FILE)

    start = datetime.fromisoformat(session["start_time"])
    end = datetime.now()

    minutes = int((end - start).total_seconds() / 60)

    date_str = end.strftime("%Y-%m-%d")
    time_str = end.strftime("%H:%M")

    filename = f"{date_str}.txt"
    filepath = os.path.join(LOG_FOLDER, filename)

    line = f"[{time_str}] {session['subject']} - {session['topic']} - {minutes} min\n"

    with open(filepath, "a", encoding="utf-8") as f:
        f.write(line)

    return jsonify({
        "status": "logged",
        "minutes": minutes
    })


# Get Summary
@app.route("/get-summary")
def get_summary():

    total = 0
    logs = []

    for file in sorted(os.listdir(LOG_FOLDER)):

        if not file.endswith(".txt"):
            continue

        path = os.path.join(LOG_FOLDER, file)

        with open(path, "r", encoding="utf-8") as f:

            for line in f:
                try:
                    mins = int(line.split("-")[-1].replace("min", "").strip())
                    total += mins
                    logs.append(line.strip())
                except:
                    pass

    return jsonify({
        "total_minutes": total,
        "logs": logs
    })


if __name__ == "__main__":
    app.run()

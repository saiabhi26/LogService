import json
import time
from pathlib import Path

from flask import Flask, jsonify, request, Response

app = Flask(__name__)

LOG_FILE = Path(__file__).with_name("logs.json")
PAGE_SIZE = 10


@app.get("/")
def get_logs():
    page = int(request.args.get("page", "1"))
    instance_id = request.args.get("instance_id", "gpu-1")

    with LOG_FILE.open(encoding="utf-8") as file:
        logs_by_instance = json.load(file)
        
    if instance_id == "":
        instance_id = "gpu-1"

    logs = logs_by_instance.get(instance_id)
    if logs is None:
        return jsonify(error="Instance not found"), 404

    start = (page - 1) * PAGE_SIZE
    end = start + PAGE_SIZE

    return jsonify(
        logs=logs[start:end],
        page=page,
        pageSize=PAGE_SIZE,
        total=len(logs),
    )

@app.get("/stream")
def stream_logs():
    with LOG_FILE.open(encoding="utf-8") as file:
        logs_by_instance = json.load(file)
    
    instance_id = request.args.get("instance_id", "gpu-1")
    logs = logs_by_instance.get(instance_id)
    print(logs)
    if logs is None:
        return jsonify(error="Instance not found"), 404

    def generate():
        for index, log in enumerate(logs):
            time.sleep(2)
            yield json.dumps(f"data: {json.dumps(log)}\n\n") + "\n"

    return Response(generate(), mimetype="text/event-stream")

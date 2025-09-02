from flask import Flask, jsonify,request, abort
import subprocess
import os
import time
from queue import Queue
from threading import Thread
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

app = Flask(__name__)

API_KEY = "Secret@123"

@app.before_request
def check_auth():
    key = request.headers.get("X-API-Key")
    if key != API_KEY:
        abort(401)

build_logs = {}
task_queue = Queue()
build_status = {}

def worker():
    while True:
        tag, path, build_id = task_queue.get()
        build_status[build_id] = "running"
        try:
            result = subprocess.run(
                ["docker", "build", "-t", tag, path],
                capture_output=True, text=True, check=True
            )
            build_logs[build_id] = result.stdout
            build_status[build_id] = "success"
        except subprocess.CalledProcessError as e:
            build_logs[build_id] = e.stderr
            build_status[build_id] = "failed"
        task_queue.task_done()

Thread(target=worker, daemon=True).start()


@app.route("/build", methods= ["POST"])
def build_docker():
    data = request.json
    path = data.get("path",".")
    tag = data.get("tag","my-image:latest")
    build_id = str(int(time.time()))

    if not os.path.exists(path):
        return jsonify({"error": "Path does not exist"}), 400

    task_queue.put((tag,path, build_id))
    build_status[build_id] = "queued"
    return jsonify({"id":build_id, "status": "queued"})


@app.route("/logs/<build_id>", methods=["GET"])
def get_logs(build_id):
    return jsonify({"logs": build_logs.get(build_id, "No logs found")})

@app.route("/status/<build_id>", methods=["GET"])
def get_status(build_id):
    return jsonify({"status": build_status.get(build_id, "Unknown build id")})

@app.route("/compose", methods=["POST"])
def compose_up():
    path = request.json.get("path",".")
    result = subprocess.run(
        ["docker-compose","-f", f"{path}/docker-compose.yml", "up", "--build", "-d"],
        capture_output=True, text=True
    )
    return jsonify({"output": result.stdout, "error": result.stderr})

@app.route("/run", methods=["POST"])
def run_container():
    data = request.json
    tag = data.get("tag")
    name = data.get("name", "my-container")

    if not tag:
        return jsonify({"error": "Image tag required"}), 400

    result = subprocess.run(
        ["docker", "run", "-d", "--name", name, tag],
        capture_output=True, text=True
    )
    return jsonify({"output": result.stdout, "error": result.stderr})

@app.route("/stop", methods=["POST"])
def stop_container():
    data = request.json
    name = data.get("name")

    if not name:
        return jsonify({"error": "Container name required"}), 400

    result = subprocess.run(
        ["docker", "stop", name],
        capture_output=True, text=True
    )
    return jsonify({"output": result.stdout, "error": result.stderr})


@app.route("/restart", methods=["POST"])
def restart_container():
    data = request.json
    name = data.get("name")

    if not name:
        return jsonify({"error": "Container name required"}), 400

    result = subprocess.run(
        ["docker", "restart", name],
        capture_output=True, text=True
    )
    return jsonify({"output": result.stdout, "error": result.stderr})


@app.route("/containers", methods=["GET"])
def list_containers():
    result = subprocess.run(
        ["docker", "ps", "--format", "{{.ID}} {{.Names}} {{.Status}}"],
        capture_output=True, text=True
    )
    containers = result.stdout.strip().split("\n") if result.stdout else []
    return jsonify({"containers": containers})


@app.route("/images", methods=["GET"])
def list_images():
    result = subprocess.run(
        ["docker", "images", "--format", "{{.Repository}}:{{.Tag}} {{.ID}} {{.Size}}"],
        capture_output=True, text=True

    )
    images = result.stdout.strip().split("\n") if result.stdout else []
    return jsonify({"images": images})


class DockerfileHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.src_path.endswith("Dockerfile"):
            print("🔄 Dockerfile changed, rebuilding...")
            subprocess.run(["curl", "-X", "POST", "http://localhost:5000/build", "-H", "Content-Type: application/json", "-d", '{"path":"."}'])


def start_watcher():
    path = "."
    event_handler = DockerfileHandler()
    observer = Observer()
    observer.schedule(event_handler, path, recursive=False)
    observer.start()

    try:
        while True:
            pass
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
    
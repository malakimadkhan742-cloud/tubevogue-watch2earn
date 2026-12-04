import os
import json
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

DATA_FILE = "videos.json"
ADMIN_PASSWORD = "admin123"  # Change this to your private password

# Default starter videos if videos.json doesn't exist yet
DEFAULT_VIDEOS = [
    {"id": "aqz-KE-bpKQ", "title": "Big Buck Bunny 4K — Full Short Film", "duration": 60},
    {"id": "LXb3EKWsInQ", "title": "Costa Rica in 4K HDR — Full Showcase", "duration": 45}
]

def load_videos():
    if not os.path.exists(DATA_FILE):
        save_videos(DEFAULT_VIDEOS)
        return DEFAULT_VIDEOS
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_videos(videos):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(videos, f, indent=2)

# 1. Public Route for All Users (No Admin Button Shown)
@app.route("/")
def public_home():
    return render_template("index.html", is_admin_route=False)

# 2. Private Admin Route (Only You Know This URL)
@app.route("/admin-secret-99")
def admin_home():
    return render_template("index.html", is_admin_route=True)

# 3. API: Fetch Shared Videos for All Users
@app.route("/api/videos", methods=["GET"])
def get_videos():
    return jsonify(load_videos())

# 4. API: Admin Add Video (Saves Globally for All Visitors)
@app.route("/api/videos/add", methods=["POST"])
def add_video():
    data = request.json or {}
    if data.get("password") != ADMIN_PASSWORD:
        return jsonify({"error": "Unauthorized"}), 401

    video_id = data.get("id", "").strip()
    title = data.get("title", "").strip()
    duration = int(data.get("duration", 60))

    if not video_id or len(video_id) != 11:
        return jsonify({"error": "Invalid YouTube ID"}), 400

    videos = load_videos()
    if any(v["id"] == video_id for v in videos):
        return jsonify({"error": "Video already exists"}), 400

    videos.insert(0, {
        "id": video_id,
        "title": title or f"Curated Video ({video_id})",
        "duration": duration
    })
    save_videos(videos)
    return jsonify({"status": "ok", "videos": videos})

# 5. API: Admin Remove Video
@app.route("/api/videos/remove", methods=["POST"])
def remove_video():
    data = request.json or {}
    if data.get("password") != ADMIN_PASSWORD:
        return jsonify({"error": "Unauthorized"}), 401

    video_id = data.get("id", "").strip()
    videos = [v for v in load_videos() if v["id"] != video_id]
    save_videos(videos)
    return jsonify({"status": "ok", "videos": videos})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
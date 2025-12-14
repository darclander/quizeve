from flask import Flask, jsonify, send_from_directory
from flask_socketio import SocketIO, join_room, emit
from flask_cors import CORS
import random
import string

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)
app.config["SECRET_KEY"] = "secret"
socketio = SocketIO(app, cors_allowed_origins="*")

# In-memory room storage
rooms = {}

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_spa(path):
    return send_from_directory(app.static_folder, "index.html")

# Optional: room route (unique function)
@app.route("/room/<room_code>")
def serve_room(room_code):
    return send_from_directory(app.static_folder, "index.html")

def generate_room_code():
    return "".join(random.choices(string.ascii_uppercase, k=4))

@app.route("/create-room", methods=["POST"])
def create_room():
    room_code = generate_room_code()
    rooms[room_code] = {"players": []}
    print("Room created:", room_code)
    return jsonify({"room_code": room_code})

@socketio.on("join_room")
def handle_join(data):
    room = data["room"]
    username = data["username"]
    icon = data.get("icon", "")
    sound = data.get("sound", "")
    is_host = data.get("is_host", False)

    # If the room doesn't exist, create it automatically
    if room not in rooms:
        rooms[room] = {"host": None, "players": []}

    join_room(room)

    player = {"name": username, "icon": icon, "sound": sound}

    if player not in rooms[room]["players"]:
        rooms[room]["players"].append(player)

    if is_host and rooms[room]["host"] is None:
        rooms[room]["host"] = username

    emit("room_update", rooms[room], room=room)

if __name__ == "__main__":
    socketio.run(app, debug=True)


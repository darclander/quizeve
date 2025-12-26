from flask import Flask, jsonify, request, send_from_directory
from flask_socketio import SocketIO, join_room, emit
from flask_cors import CORS
import random
import string

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)
app.config["SECRET_KEY"] = "secret"
socketio = SocketIO(app, cors_allowed_origins="*")

# In-memory storage
rooms = {}
socket_to_player = {}

def generate_room_code():
    return "".join(random.choices(string.ascii_uppercase, k=4))

# Serve SPA
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_spa(path):
    return send_from_directory(app.static_folder, "index.html")

# Create room API
@app.route("/create-room", methods=["POST"])
def create_room():
    room_code = generate_room_code()
    rooms[room_code] = {"players": [], "host": None, "presses": [], "current_buzz": None}
    return jsonify({"room_code": room_code})

# Get room info API
@app.route("/room/<room_code>", methods=["GET"])
def get_room(room_code):
    room = rooms.get(room_code)
    if not room:
        return jsonify({"error": "Room not found"}), 404
    return jsonify(room | {"room_code": room_code})

# Socket.IO handlers
@socketio.on("join_room")
def handle_join(data):
    print("Handle join")
    room = data["room"]
    username = data["username"]
    icon = data.get("icon", "")
    sound = data.get("sound", "")
    score = data.get("score", 0)
    is_host = data.get("is_host", False)
    is_spectator = data.get("is_spectator", False)

    if room not in rooms:
        rooms[room] = {"players": [], "host": None, "presses": [], "current_buzz": None}
    
    # Determine if this user is the host
    if rooms[room]["host"] is None:
        rooms[room]["host"] = username
        is_host = True
    else:
        is_host = (rooms[room]["host"] == username)

    join_room(room)

    socket_to_player[request.sid] = username

    # Add player if not already in the room
    if username not in [p["name"] for p in rooms[room]["players"]]:
        player = {"name": username, "icon": icon, "sound": sound, "is_host": is_host, "score": 0}
        rooms[room]["players"].append(player)
        if is_host and rooms[room]["host"] is None:
            rooms[room]["host"] = username

    emit("room_update", rooms[room], room=room)

@socketio.on("press_button")
def handle_press(data):
    print("Handle press")
    room = data["room"]
    username = data["username"]
    room_data = rooms[room]
    print(room_data)

    # only first player can buzz in
    if not room_data["current_buzz"]:
        room_data["current_buzz"] = username
        emit("player_buzzed", {"name": username}, room=room)

@socketio.on("buzz_result")
def buzz_result(data):
    room = data["room"]
    result = data["result"]
    room_data = rooms[room]

    player = next((p for p in room_data["players"] if p["name"] == room_data["current_buzz"]), None)
    if player and result == "correct":
        player["score"] += 100  # award point

    room_data["current_buzz"] = None
    room_data["pressed_players"] = []  # reset for next question

    emit("buzz_result", {"result": result, "player": player}, room=room)
    emit("room_update", room_data, room=room)

@socketio.on("reset_presses")
def handle_reset(data):
    room = data["room"]
    username = data.get("username")  # who requested

    # Only host can reset
    if rooms[room]["host"] != username:
        return

    emit("reset_presses", {}, room=room)

@socketio.on("load_config")
def handle_load_config(data):
    room = data["room"]
    config = data["config"]  # JSON sent by host

    if room in rooms and rooms[room]["host"] == data["username"]:
        rooms[room]["config"] = config
        rooms[room]["revealed"] = {}  # reset revealed questions
        emit("config_loaded", config, room=room)


@socketio.on("reveal_question")
def handle_reveal_question(data):
    room = data["room"]
    stage = data["stage"]
    category = data["category"]
    value = data["value"]

    key = f"{stage}:{category}:{value}"
    rooms[room]["revealed"][key] = True

    # broadcast the revealed question to all players
    question_text = rooms[room]["config"][stage]["categories"][category][value]
    emit("question_revealed", {"stage": stage, "category": category, "value": value, "text": question_text}, room=room)



if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)


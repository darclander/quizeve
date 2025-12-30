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
        rooms[room] = {"players": [], "host": None, "presses": [], "current_buzz": None, "config": None}

    config = rooms[room].get("config", None)
    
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
    current_question = room_data.get("current_question")
    # print(room_data)

    if not current_question:
        return

    if username in current_question["attempted_players"]:
        emit("buzz_denied", {
            "reason": "already_attempted"
        }, room=request.sid)
        return

    # only first player can buzz in
    if not room_data["current_buzz"]:
        room_data["current_buzz"] = username
        emit("button_pressed", {"name": username}, room=room)
        emit("player_buzzed", {"name": username}, room=room)
    else:
        cur_buzz = room_data["current_buzz"]
        print(f"Cannot buzz... {cur_buzz} already buzzed!")


def reset_buzz(room_data):
    print("Resetting room data for buzz")
    room_data["current_buzz"] = None
    room_data["pressed_players"] = []
    # room_data["current_question"] = None  # question has been resolved

@socketio.on("buzz_result")
def buzz_result(data):
    room = data["room"]
    result = data["result"]
    room_data = rooms[room]

    current_question = room_data.get("current_question")
    if not current_question:
        reset_buzz(room_data)
        return  # no active question

    player_name = room_data.get("current_buzz")
    player = next((p for p in room_data["players"] if p["name"] == player_name), None)

    if player and result == "correct":
        # Award points equal to the value of the question
        player["score"] += current_question.get("value", 0)
        room_data["current_question"] = None
        print("data: ", room_data["current_question"])
    if player and result == "wrong":
        player["score"] -= current_question.get("value", 0)
        current_question["attempted_players"].append(player["name"])

    # Reset current buzz and pressed players
    reset_buzz(room_data)

    # Broadcast results
    print(room_data["current_question"])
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

    # Compose unique key
    key = f"{stage}:{category}:{value}"

    # Mark question as revealed
    if "revealed" not in rooms[room]:
        rooms[room]["revealed"] = {}
    rooms[room]["revealed"][key] = True

    # Set the current active question in the room
    rooms[room]["current_question"] = {
        "stage": stage,
        "category": category,
        "value": int(value),
        "key": key,
        "answered_by": None,
        "attempted_players": []
    }

    # Broadcast the revealed question to all players
    question_text = rooms[room]["config"][stage]["categories"][category][value]
    emit(
        "question_revealed",
        {
            "stage": stage,
            "category": category,
            "value": value,
            "text": question_text,
            "can_buzz": True
        },
        room=room
    )

@socketio.on("close_question")
def handle_close_question(data):
    room = data["room"]

    if room not in rooms:
        return

    # Clear current question for the room
    rooms[room]["current_question"] = None
    rooms[room]["current_buzz"] = None
    rooms[room]["presses"] = []

    print("closing question")

    emit("room_update", rooms[room], room=room)



if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)


from flask import Flask, jsonify
from flask_socketio import SocketIO, join_room, emit
import random
import string

app = Flask(__name__)
app.config["SECRET_KEY"] = "secret"
socketio = SocketIO(app, cors_allowed_origins="*")

# In-memory room storage
rooms = {}

def generate_room_code():
    return "".join(random.choices(string.ascii_uppercase, k=4))

@app.route("/create-room", methods=["POST"])
def create_room():
    room_code = generate_room_code()
    rooms[room_code] = {
        "players": []
    }
    return jsonify({"room_code": room_code})

@socketio.on("join_room")
def handle_join(data):
    room = data["room"]
    username = data["username"]

    if room not in rooms:
        emit("error", "Room does not exist")
        return

    join_room(room)
    rooms[room]["players"].append(username)

    emit("room_update", rooms[room], room=room)

if __name__ == "__main__":
    socketio.run(app, debug=True)


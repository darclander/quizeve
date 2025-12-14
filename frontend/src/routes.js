// src/routes.js
import Lobby from "./screens/Lobby.svelte";
import JoinRoom from "./screens/JoinRoom.svelte";
import Room from "./screens/Room.svelte";

export default {
  "/": Lobby,
  "/join": JoinRoom,
  "/room/:roomCode": Room
};

<script>
  import { onMount } from "svelte";
  import io from "socket.io-client";
  import Lobby from "./screens/Lobby.svelte";
  import JoinRoom from "./screens/JoinRoom.svelte";
  import Room from "./screens/Room.svelte";

  let socket;
  let screen = "lobby";
  let roomCode = "";
  let player = {};

  onMount(() => {
    socket = io("http://localhost:5000");

    // Check URL for room
    const path = window.location.pathname;
    const match = path.match(/^\/room\/([A-Z0-9]+)$/i);
    if (match) {
      roomCode = match[1].toUpperCase();
      screen = "join"; // or "room" if auto-join
    }
  });

  function goToJoin() {
    screen = "join";
    roomCode = "";
  }

  function handleJoined(event) {
    roomCode = event.detail.roomCode;
    player = event.detail.player;
    screen = "room";
  }

  async function createRoom() {
    const res = await fetch("/create-room", { method: "POST" });
    const data = await res.json();
    roomCode = data.room_code;

    // Auto-join as host
    player = { name: "Admin", icon: "🦄", sound: "meow" };
    socket.emit("join_room", {
      room: roomCode,
      username: player.name,
      icon: player.icon,
      sound: player.sound,
      is_host: true
    });

    screen = "room";
    history.pushState({}, "", `/room/${roomCode}`);
  }
</script>

{#if screen === "lobby"}
  <Lobby on:create={createRoom} on:join={goToJoin}/>
{:else if screen === "join"}
  <JoinRoom {socket} {roomCode} on:joined={handleJoined}/>
{:else if screen === "room"}
  <Room {roomCode} {socket} {player}/>
{/if}

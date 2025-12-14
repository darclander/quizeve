<script>
  import Router, { push } from "svelte-spa-router";
  import routes from "./routes.js";
  import io from "socket.io-client";

  // Socket instance shared across the app
  const socket = io("http://localhost:5000");

  // Optional: you can keep some global player state here
  let player = {};

  // Function to create a room
  async function createRoom() {
    const res = await fetch("/create-room", { method: "POST" });
    const data = await res.json();
    const roomCode = data.room_code;

    // Auto-join as host
    player = { name: "Admin", icon: "🦄", sound: "meow" };
    socket.emit("join_room", {
      room: roomCode,
      username: player.name,
      icon: player.icon,
      sound: player.sound,
      is_host: true
    });

    // Navigate to room
    push(`/room/${roomCode}`);
  }

  // Function to handle JoinRoom completion
  function handleJoined(event) {
    player = event.detail.player;
    const roomCode = event.detail.roomCode;
    push(`/room/${roomCode}`);
  }
</script>

<Router {routes} let:params>
  <!-- You can pass the socket and player as props to every page -->
  <svelte:component this={params.component}
                    {socket}
                    {player}
                    {params}
                    on:joined={handleJoined}
                    on:createRoom={createRoom} />
</Router>

<script>
  import { onMount, onDestroy } from "svelte";
  import io from "socket.io-client";

  export let params;
  const roomCode = params.roomCode;

  const username = localStorage.getItem("username");
  const icon = localStorage.getItem("icon");
  const sound = localStorage.getItem("sound");

  let socket;
  let players = [];
  let pressedBy = [];
  let isHost = false;

  onMount(() => {
    if (!username) {
      alert("Enter a name first");
      return;
    }

    socket = io("http://192.168.1.156:5000");

    socket.emit("join_room", { room: roomCode,
                                username: username, 
                                is_spectator: localStorage.getItem("isSpectator") === "true",
                                icon: icon,
                                sound: sound });

    socket.on("room_update", (data) => {
      players = data.players;

      // Update host flag based on server
      const me = players.find(p => p.name === username);
      isHost = me?.is_host ?? false;
    });

    socket.on("button_pressed", (data) => {
        console.log(players)
      if (!pressedBy.includes(data.name)) {
        pressedBy = [...pressedBy, data.name];
      }
        const player = players.find(p => p.name === data.name);
        if (player?.sound) {
            const audio = new Audio(`/sounds/${player.sound}.mp3`);
            audio.play();
        }
    });

    socket.on("reset_presses", () => {
      pressedBy = [];
    });
  });

  onDestroy(() => {
    socket?.disconnect();
  });

  function pressButton() {
    socket.emit("press_button", { room: roomCode });
  }

  function resetPresses() {
    socket.emit("reset_presses", { room: roomCode, username });
  }
</script>

<div class="page">
  <div class="card">
    <h2>Room {roomCode}</h2>

    <h3>Players</h3>
    <ul>
      {#each players as p}
        <span>{p.icon}</span> <strong>{p.name}</strong> ({p.sound}) {p.is_host ? "(host)" : ""}
      {/each}
    </ul>

    <button on:click={pressButton}>Press</button>

    {#if pressedBy.length}
      <h3>Pressed by</h3>
      <ul>
        {#each pressedBy as name}
          <li>{name}</li>
        {/each}
      </ul>
    {/if}

    {#if isHost}
      <h3>Host Controls</h3>
      <button on:click={resetPresses}>Reset Presses</button>
      <!-- add more host-only buttons here -->
    {/if}
  </div>
</div>

<div class="page">
  <div class="card">
    <h2>Room {roomCode}</h2>

    <ul>
      {#each players as p}
        <li>{p.name}</li>
      {/each}
    </ul>

    <button on:click={pressButton}>
      Press
    </button>
     {#if pressedBy.length}
      <h3>Pressed by</h3>
      <ul>
        {#each pressedBy as name}
          <li>{name}</li>
        {/each}
      </ul>
    {/if}
    {#if isHost}
      <h3>Host Controls</h3>
      <button on:click={resetPresses}>Reset Presses</button>
    {/if}
  </div>
</div>
<style>
.page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: #e6f0fa;
}

.card {
  background: white;
  padding: 28px;
  border-radius: 14px;
  width: 360px;
  text-align: center;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

ul {
  list-style: none;
  padding: 0;
  margin-bottom: 16px;
}

li {
  padding: 8px;
  margin-bottom: 6px;
  background: #f1f6fd;
  border-radius: 6px;
}

button {
  width: 100%;
  padding: 12px;
  border-radius: 10px;
  border: none;
  background: #5fa8ff;
  color: white;
  font-size: 16px;
}
</style>
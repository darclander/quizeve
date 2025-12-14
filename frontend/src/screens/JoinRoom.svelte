<script>
  import { createEventDispatcher, onMount } from "svelte";

  export let socket;
  export let roomCode = ""; // optional, may come from URL

  const dispatch = createEventDispatcher();

  let roomInput = ""; // room code input field
  let username = "";
  let icon = "🐱";
  let sound = "meow";
  let error = "";

  onMount(() => {
    // initialize roomInput from prop if provided
    roomInput = roomCode || "";
  });

  function joinRoom() {
    const codeToJoin = roomInput.trim().toUpperCase();
    if (!codeToJoin || !username) {
      error = "Room code and username are required";
      return;
    }

    const playerData = { name: username, icon, sound };

    socket.emit("join_room", {
      room: codeToJoin,
      username,
      icon,
      sound,
      is_host: false
    });

    dispatch("joined", { roomCode: codeToJoin, player: playerData });

    // update URL to match the room
    history.pushState({}, "", `/room/${codeToJoin}`);
  }
</script>

<div class="join-room">
  <h2>Join a Room</h2>

  
    <input placeholder="Room Code" bind:value={roomInput} />

    <input placeholder="Your Name" bind:value={username} />

  <label>Icon:</label>
  <select bind:value={icon}>
    <option>🐱</option>
    <option>🐶</option>
    <option>🦊</option>
    <option>🐸</option>
  </select>

  <label>Sound:</label>
  <select bind:value={sound}>
    <option>meow</option>
    <option>woof</option>
    <option>croak</option>
    <option>hiss</option>
  </select>

  <button on:click={joinRoom}>Join Room</button>

  {#if error}
    <p style="color:red">{error}</p>
  {/if}
</div>
<style>
.join-room {
  height: 100vh;                 /* full viewport height */
  display: flex;
  flex-direction: column;
  justify-content: center;       /* vertical centering */
  align-items: center;           /* horizontal centering */
  gap: 10px;                     /* space between elements */
  font-family: Arial, sans-serif;
  background: #0b1c2d;
  color: white;
}

input, select, button {
  padding: 10px;
  margin: 5px 0;
  font-size: 16px;
  border-radius: 5px;
  border: none;
}

button {
  background-color: #1e90ff;
  color: white;
  cursor: pointer;
}

button:hover {
  background-color: #1c86ee;
}
</style>
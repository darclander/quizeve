<script>
    import { onMount, onDestroy } from "svelte";
    import io from "socket.io-client";

    export let params;
    const roomCode = params.roomCode;

    const username = localStorage.getItem("username");
    const icon = localStorage.getItem("icon");
    const sound = localStorage.getItem("sound");

    let socket;
    let config = {};
    let revealed = {};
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

        
    socket.on("config_loaded", (c) => {
        console.log("Config loaded")
        config = c;
        revealed = {};
    });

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

    socket.on("question_revealed", (data) => {
      const key = `${data.stage}:${data.category}:${data.value}`;
      revealed[key] = data.text;
    });
    
    socket.on("player_buzzed", (data) => {
        currentBuzz = data.name;
    });
  });

    let currentBuzz = null;



    function handleBuzzResult(result) {
        socket.emit("buzz_result", { room: roomCode, result });
        currentBuzz = null;
    }

  function loadConfig(event) {
    const file = event.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = () => {
      const json = JSON.parse(reader.result);
      socket.emit("load_config", { room: roomCode, username, config: json });
    };
    reader.readAsText(file);
  }

  function revealQuestion(stage, category, value) {
    socket.emit("reveal_question", { room: roomCode, stage, category, value });
  }

  onDestroy(() => {
    socket?.disconnect();
  });

  function pressButton() {
    socket.emit("press_button", { room: roomCode, username: username });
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

    {#if !isHost && !localStorage.getItem("isSpectator")}
        <button on:click={pressButton} disabled={pressedPlayers.includes(username) || currentBuzz}>Press!</button>
    {/if}

    {#if pressedBy.length}
      <h3>Pressed by</h3>
      <ul>
        {#each pressedBy as name}
          <li>{name}</li>
        {/each}
      </ul>
    {/if}

    {#if isHost}
        {#if currentBuzz}
            <!-- Full-screen display of buzzed player -->
            <div class="buzz-screen">
            <h1>{currentBuzz} buzzed in!</h1>
            <button on:click={() => handleBuzzResult("correct")}>Correct</button>
            <button on:click={() => handleBuzzResult("wrong")}>Wrong</button>
            </div>
        {/if}
    {/if}

    {#if isHost}
      <h3>Host Controls</h3>
      <button on:click={resetPresses}>Reset Presses</button>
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
      <input type="file" on:change={loadConfig} />
    {/if}

  </div>
</div>



<div class="board">
  {#each Object.keys(config) as stage}
    <h3>{stage}</h3>
    {#each Object.keys(config[stage].categories) as category}
      <h4>{category}</h4>
        {#each Object.keys(config[stage].categories[category]) as value}
        <button on:click={() => isHost && revealQuestion(stage, category, value)}>
            {revealed[`${stage}:${category}:${value}`] ? revealed[`${stage}:${category}:${value}`] : value}
        </button>
        {/each}
    {/each}
  {/each}
</div>


<style>
.buzz-screen {
  position: fixed;
  top:0;
  left:0;
  width: 100%;
  height: 100%;
  background: #5fa8ff;
  display:flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color:white;
  font-size: 3rem;
  z-index: 1000;
}
.buzz-screen button {
  margin-top: 20px;
  padding: 16px 32px;
  font-size: 2rem;
  border:none;
  border-radius: 10px;
  background:white;
  color:#5fa8ff;
  cursor:pointer;
}
.board {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 10px;
  margin-top: 20px;
}

button {
  padding: 12px;
  border-radius: 8px;
  border: none;
  background: #5fa8ff;
  color: white;
  font-size: 14px;
  cursor: pointer;
}

button:disabled {
  background: #ccc;
  cursor: default;
}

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
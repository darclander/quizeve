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

    socket = io("http://192.168.1.91:5000");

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

<header class="players-bar">
  <!-- Players (evenly spaced) -->
  {#each players as p, i}
    <div 
      class="player {currentBuzz === p.name ? 'active' : ''}"
      style="left: {(players.length === 1 ? 50 : (i / (players.length - 1)) * 100)}%;">
      <div class="icon-name">
        <span class="icon">{p.icon}</span>
        <span class="name">{p.name}</span>
      </div>
      <div class="score">score: {p.score}</div>
    </div>
  {/each}

  <!-- Room code in top-right corner -->
  <div class="room-code">
    {roomCode}
  </div>
</header>



<div class="page">
  {#if !isHost}
  <div class="card">
    <button class="press-button" on:click={pressButton}>
      Press
    </button>
  </div>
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
  
  <div class="board">
  {#each Object.keys(config) as stage}
    <div class="stage">
      <div class="stage-title">{stage}</div>

      <div class="categories">
        {#each Object.keys(config[stage].categories) as category}
          <div class="category-column">
            <div class="category-title">{category}</div>

            {#each Object.keys(config[stage].categories[category]) as value}
              <button
                class="question {revealed[`${stage}:${category}:${value}`] ? 'revealed' : ''}"
                on:click={() => isHost && revealQuestion(stage, category, value)}
              >
                {revealed[`${stage}:${category}:${value}`] 
                  ? revealed[`${stage}:${category}:${value}`] 
                  : value}
              </button>
            {/each}
          </div>
        {/each}
      </div>
    </div>
  {/each}
</div>


  {#if isHost}
    <div class="host-controls">
      <button on:click={() => document.getElementById("configFile").click()}>
        Load Configuration
      </button>
      <input type="file" id="configFile" accept=".json" on:change={loadConfig} style="display:none"/>
    </div>
  {/if}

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
  z-index: 49;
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

/* BOARD */
.board {
  display: flex;
  flex-direction: column;
  gap: 40px; /* space between stages */
  margin: 20px auto;
  max-width: 1400px;
}

.stage {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.stage-title {
  font-size: 1.8rem;
  font-weight: bold;
  text-align: center;
  margin-bottom: 10px;
}

.categories {
  display: flex;
  justify-content: center;
  gap: 10px; /* space between category columns */
}

.category-column {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.category-title {
  background-color: #1f2937;
  color: white;
  font-weight: bold;
  padding: 12px;
  border-radius: 6px 6px 0 0;
  width: 180px; /* wider to match bigger buttons */
  text-align: center;
  margin-bottom: 8px;
}

.question {
  width: 180px;   /* bigger width */
  height: 120px;  /* taller buttons */
  margin-bottom: 10px;
  border: none;
  border-radius: 8px;
  background-color: #1e40af;
  color: white;
  font-weight: bold;
  font-size: 1.0rem; /* larger font */
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.1s, background-color 0.2s;
}

.question:hover {
  background-color: #2563eb;
  transform: scale(1.05);
}

.question:active {
  background-color: #1d4ed8;
  transform: scale(0.95);
}

.question.revealed {
  background-color: #facc15;
  color: black;
}



/***/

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
  /* background: white; */
  padding: 28px;
  border-radius: 14px;
  display: flex;
  align-items: center;       /* vertical centering */
  justify-content: center;   /* horizontal centering */
  width: 360px;
  text-align: center;
  /* box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12); */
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

/* PLAYERS */

.players-bar {
  position: relative;
  width: 100%;
  height: 4rem;
  border-bottom: 1px solid #ddd;
  background: #FEFEFE;

  position: sticky;
  top: 0;
  z-index: 50;
}

.player {
  position: absolute;
  top: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  padding: 2px 6px;
  border-radius: 6px;
  /* background: white; */
}

.player.active {
  background-color: #ffeeba;
}

.icon-name {
  display: flex;
  align-items: center;
  gap: 4px; /* space between icon and name */
  justify-content: center;
}

.icon {
  font-size: 1.5rem;
}

.name {
  font-weight: 500;
}

.score {
  font-size: 0.9rem;
  color: #333;
}

.room-code {
  position: absolute;
  top: 50%;
  right: 1%;
  transform: translateY(-50%);
  font-weight: bold;
  padding: 4px 8px;
  border-radius: 6px;
}

/* BUTTON */
.press-button {
  width: 120px;          /* diameter */
  height: 120px;         /* diameter */
  border-radius: 50%;    /* makes it a circle */
  background-color: #1e40af; /* blue */
  color: white;
  font-size: 1.5rem;
  font-weight: bold;
  border: none;
  cursor: pointer;

  display: flex;
  align-items: center;
  justify-content: center;

  transition: transform 0.1s, background-color 0.2s;
}

.press-button:hover {
  background-color: #2563eb; /* slightly brighter on hover */
  transform: scale(1.05);
}

.press-button:active {
  background-color: #1d4ed8;
  transform: scale(0.95);
}


</style>
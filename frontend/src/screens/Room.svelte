<script>
    import { onMount, onDestroy } from "svelte";
    import io from "socket.io-client";
    import { fly, scale, fade } from 'svelte/transition';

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
    $: hasAttempted = currentQuestion?.attempted_players?.includes(username) ?? false;
    let question_text = "";

    // Stage tabs
    let activeStage = null;
    $: stages = Object.keys(config ?? {});
    $: if (!stages.includes(activeStage)) activeStage = stages[0] ?? null;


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
      config = data.config;
      revealed = data.revealed;
      currentQuestion = data.current_question;
      currentBuzz = data.current_buzz;
      console.log(data);

      // Update host flag based on server
      const me = players.find(p => p.name === username);
      isHost = me?.is_host ?? false;
    });

    socket.on("button_pressed", (data) => {
        console.log("button pressed")
      if (!pressedBy.includes(data.name)) {
        pressedBy = [...pressedBy, data.name];
      }
        const player = players.find(p => p.name === data.name);
        if (player?.sound) {
            const audio = new Audio(`/sounds/${player.sound}.wav`);
            audio.play();
        }
    });

    socket.on("reset_presses", () => {
      pressedBy = [];
    });

    socket.on("question_revealed", (data) => {
      console.log("question_revealed")
      const key = `${data.stage}:${data.category}:${data.value}`;
      currentQuestion = {
        stage: data.stage,
        category: data.category,
        value: parseInt(data.value),
        key
      };
      question_text = data.text
      revealed[key] = data.text;
    });
    
    socket.on("player_buzzed", (data) => {
        currentBuzz = data.name;
    });

    socket.on("buzz_result", (data) => {
      console.log(hasAttempted);
      currentQuestion = data.current_question;
    });
  });

  let currentBuzz = null;
  let currentQuestion = null;

  function handleBuzzResult(result) {
      socket.emit("buzz_result", { room: roomCode, result });
      currentBuzz = null;
  }

  function closeQuestion() {
    socket.emit("close_question", { room: roomCode });
  }

  function loadConfig(event) {
    const file = event.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = () => {
      const json = JSON.parse(reader.result);
      console.log(json);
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
      class="player {currentBuzz === p.name ? 'active' : ''}">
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
      <button
        class="press-button {currentQuestion ? null : 'disabled'}"
        on:click={pressButton}
        disabled={!currentQuestion || hasAttempted}
      >
        Press
      </button>
      
      {#if hasAttempted}
        <p class="info">You already attempted this question.</p>
      {/if}
    </div>
  {/if}

  {#if isHost && currentBuzz}
    <!-- Full-screen display of buzzed player -->
    <div class="buzz-screen">
      <h1>{currentBuzz} buzzed in!</h1>
      <button on:click={() => handleBuzzResult("correct")}>Correct</button>
      <button on:click={() => handleBuzzResult("wrong")}>Wrong</button>
    </div>
  {/if}
  
  {#if isHost && activeStage}
    <div class="tabs">
      {#each stages as stage}
        <button
          class="tab"
          class:active={stage === activeStage}
          on:click={() => (activeStage = stage)}
        >
          {stage}
        </button>
      {/each}
    </div>

    <div class="board">
      <div class="categories">
        {#each Object.keys(config[activeStage].categories) as category}
          <div class="category-column">
            <div class="category-title">{category}</div>

            {#each Object.keys(config[activeStage].categories[category]) as value}
              <button
                class="question {revealed[`${activeStage}:${category}:${value}`] ? 'revealed' : ''}"
                on:click={() => revealQuestion(activeStage, category, value)}
                disabled={revealed[`${activeStage}:${category}:${value}`]}>
                {revealed[`${activeStage}:${category}:${value}`]
                  ? config[activeStage].categories[category][value]
                  : value}
              </button>
            {/each}
          </div>
        {/each}
      </div>
    </div>
  {/if}

  <!-- HOST CONTROLS AT THE BOTTOM -->
  {#if isHost}
    <div class="host-controls">
      <button on:click={() => document.getElementById("configFile").click()}>
        Load Configuration
      </button>
      <input type="file" id="configFile" accept=".json" on:change={loadConfig} style="display:none"/>
    </div>
  {/if}

  {#if currentQuestion && isHost}
    <div class="question-screen"
    transition:fly={{ y: -50, duration: 300 }}
    >
        {question_text}
        <button on:click={closeQuestion}>
          Close question
        </button>
    </div>
  {/if}
</div>

<style>

.host-controls button {
  padding: 32px 64px;
}

.buzz-screen {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: #5fa8ff;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: white;
  font-size: 3rem;
  z-index: 99999;
}

.buzz-screen button {
  margin-top: 20px;
  padding: 32px 64px;
  font-size: 2rem;
  border: none;
  border-radius: 10px;
  background: white;
  color: #5fa8ff;
  cursor: pointer;
}

.question-screen {
  position: fixed;
  top: 55%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 90%;
  height: 70%;
  padding: 2rem;
  background: #facc15;
  border-radius: 20px;
  box-shadow: 0 8px 24px rgba(0,0,0,0.3);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: black;
  font-size: clamp(2rem, 8vw, 4.5rem);
  z-index: 100;
  opacity: 0.95;
}

.question-screen button {
  width: 200px;
  height: 200px;
  font-size: 1.5rem;
  border: none;
  border-radius: 50%;
  background: #1f2937;
  color: white;
  cursor: pointer;

  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 20px;
}

/* TABS */
.tabs {
  display: flex;
  gap: 8px;
  margin-top: 20px;
}

.tabs button.tab {
  width: auto;
  padding: 12px 28px;
  background: #cbd5e1;
  color: #1f2937;
  font-weight: bold;
}

.tabs button.tab.active {
  background: #1e40af;
  color: white;
}

/* BOARD */
.board {
  display: flex;
  flex-direction: column;
  gap: 40px;
  margin: 20px auto;
  max-width: 1400px;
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
  width: 350px;   /* bigger width */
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
  min-height: 100svh; /* mobile-safe viewport */
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  background: #e6f0fa;
  padding-top: clamp(60px, 8vw, 100px);
}

.card {
  padding: 28px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 360px;
  text-align: center;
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
  position: fixed;    /* always stays relative to the viewport */
  top: 0;             /* stick to top */
  left: 0;            /* align to left edge */
  width: 100%;        /* stretch full width */
  display: flex;
  align-items: center;
  justify-content: flex-start; /* or space-between */
  padding: 1%;
  background-color: #f3f4f6;
  z-index: 1000;      /* stay above other content */
  box-shadow: 0 2px 4px rgba(0,0,0,0.1); /* optional shadow */
}

.player {
  padding: 1%; /* padding around each player */
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-right: 10px; /* optional extra spacing between players */
}

.player.active {
  border: 2px solid #f59e0b; /* highlight active player */
  border-radius: 6px;
}

.icon-name {
  display: flex;
  align-items: center;
  gap: 4px; /* space between icon and name */
}

.score {
  font-size: 0.9rem;
  margin-top: 2px;
}

.room-code {
  position: absolute;
  right: 5%; /* top-right corner */
  top: 50%;
  transform: translateY(-50%);
  font-weight: bold;
}

/* BUTTON */
.press-button {
  width: 150px;
  height: 150px;
  border-radius: 50%;
  background-color: #ef4444; /* active color (red) */
  color: white;
  font-size: 1.5rem;
  font-weight: bold;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.1s, background-color 0.2s;
}

.press-button:hover:enabled {
  transform: scale(1.05);
  background-color: #f87171; /* lighter red on hover */
}

.press-button:active:enabled {
  transform: scale(0.95);
  background-color: #dc2626; /* darker red on click */
}

.press-button.disabled {
  background-color: #9ca3af; /* gray */
  cursor: not-allowed;
}

</style>
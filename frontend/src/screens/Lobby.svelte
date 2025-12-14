<script>
  import { createEventDispatcher } from "svelte";

  const dispatch = createEventDispatcher();

  function createRoom() {
    dispatch("create");
  }

  function joinRoom() {
    dispatch("join");
  }
</script>

<main>
  <h1>QuizEVE!</h1>

  <div class="buttons">
    <button on:click={createRoom}>Create Room</button>
    <button on:click={joinRoom}>Join Room</button>
  </div>
</main>

<style>
  main {
    height: 100vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    background: #0b1c2d;
    font-family: Arial, sans-serif;
  }

  h1 {
    color: #ffd700;
    margin-bottom: 40px;
    font-size: 48px;
  }

  .buttons {
    display: flex;
    gap: 20px;
  }

  button {
    font-size: 20px;
    padding: 15px 40px;
    border-radius: 8px;
    border: none;
    cursor: pointer;
  }

  button:first-child {
    background: #1e90ff;
    color: white;
  }

  button:last-child {
    background: #32cd32;
    color: white;
  }
</style>

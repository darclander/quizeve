<script>
    import { push } from "svelte-spa-router";
    let roomCode = "";
    let username = "";
    let icon = "🐱";
    let sound = "fart";

    function join() {
        if (!roomCode) return alert("Enter room code");
        localStorage.setItem("username", username || "");
        localStorage.setItem("icon", icon);
        localStorage.setItem("sound", sound);
        localStorage.setItem("isSpectator", username === "" ? "true" : "false");
        push(`/room/${roomCode}`);
    }
</script>

<div class="page">
  <div class="card">
    <h2>Join Room</h2>

    <input placeholder="Room Code" bind:value={roomCode} />
    <input placeholder="Your name (optional)" bind:value={username} />
    <label>Icon:</label>
    <select bind:value={icon}>
      <option>🐱</option>
      <option>🐶</option>
      <option>🦊</option>
      <option>🐸</option>
    </select>

    <label>Sound:</label>
    <select bind:value={sound}>
      <option>fart</option>
      <option>wow</option>
      <option>mario</option>
      <option>punch</option>
      <option>wrong</option>
    </select>

    <button on:click={join}>
      Enter Room
    </button>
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
  width: 340px;
  text-align: center;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

input {
  width: 100%;
  padding: 12px;
  margin-bottom: 12px;
  border-radius: 8px;
  border: 1px solid #ccc;
}

button {
  width: 100%;
  padding: 12px;
  border-radius: 10px;
  border: none;
  background: #5fa8ff;
  color: white;
}
</style>

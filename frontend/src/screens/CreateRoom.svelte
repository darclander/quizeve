<script>
    import { push } from "svelte-spa-router";
    import { SOCKET_URL } from "../config.js";
    let username = "";
    let roomCode = "";

    async function createRoom() {
        if (!username) return alert("Enter your name");

        const res = await fetch(`${SOCKET_URL}/create-room`, { method: "POST" });
        const data = await res.json();
        roomCode = data.room_code;

        localStorage.setItem("username", username);
        localStorage.setItem("isHost", "true");

        // Navigate to the room as host
        push(`/room/${roomCode}`);
    }
</script>

<div class="page">
  <div class="card">
    <h2>Create Room</h2>

    <input
      placeholder="Your name"
      bind:value={username}
    />

    <button on:click={createRoom}>
      Create Room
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
  margin-bottom: 14px;
  border-radius: 8px;
  border: 1px solid #ccc;
  font-size: 16px;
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

<script>
  import { push } from "svelte-spa-router";
</script>

<div class="page">
  <div class="card">
    <h1>Quiz Game</h1>

    <button on:click={() => push("/create")}>
      Create Room
    </button>

    <button class="secondary" on:click={() => push("/join")}>
      Join Room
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
  padding: 32px;
  border-radius: 14px;
  width: 340px;
  text-align: center;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

button {
  width: 100%;
  padding: 12px;
  margin-top: 14px;
  font-size: 16px;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  background: #5fa8ff;
  color: white;
}

.secondary {
  background: #9bc4f7;
}
</style>

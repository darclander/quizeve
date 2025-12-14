<script>
  import { onMount, onDestroy } from "svelte";

  export let roomCode;
  export let socket;
  export let player;

  let players = [];

  onMount(() => {
    if (!socket) return;

    socket.on("room_update", (data) => {
      players = data.players;
    });

    socket.on("error", (msg) => alert(msg));
  });

  onDestroy(() => {
    if (!socket) return;
    socket.off("room_update");
    socket.off("error");
  });
</script>

<h2>Room {roomCode}</h2>

<h3>Players in Room:</h3>
<ul>
  {#each players as p}
    <li>
      <span>{p.icon} </span>
      <span>{p.name}</span>
    </li>
  {/each}
</ul>

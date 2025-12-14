<script>
  import Router from "svelte-spa-router";
  import Lobby from "./screens/Lobby.svelte";
  import CreateRoom from "./screens/CreateRoom.svelte";
  import JoinRoom from "./screens/JoinRoom.svelte";
  import Room from "./screens/Room.svelte";

  const routes = {
    "/": Lobby,
    "/create": CreateRoom,
    "/join": JoinRoom,
    "/room/:roomCode": Room
  };
</script>

<Router {routes} />

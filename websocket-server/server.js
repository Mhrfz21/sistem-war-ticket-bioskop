const http = require("node:http");
const { WebSocketServer, WebSocket } = require("ws");

const PORT = Number(process.env.WS_PORT || 8765);
const HOST = process.env.WS_HOST || "127.0.0.1";
const HEARTBEAT_MS = 5000;
const clients = new Set();

const server = http.createServer((request, response) => {
  if (request.url === "/health") {
    response.writeHead(200, { "Content-Type": "application/json" });
    response.end(JSON.stringify({
      status: "healthy",
      service: "war-ticket-websocket",
      online_count: clients.size
    }));
    return;
  }
  response.writeHead(404, { "Content-Type": "application/json" });
  response.end(JSON.stringify({ detail: "Not Found" }));
});

const wss = new WebSocketServer({ server });

function broadcast(event) {
  const payload = JSON.stringify({
    event,
    online_count: clients.size,
    timestamp: new Date().toISOString()
  });
  for (const client of clients) {
    if (client.readyState === WebSocket.OPEN) client.send(payload);
  }
}

wss.on("connection", (socket) => {
  clients.add(socket);
  broadcast("client_connected");

  socket.on("message", (message) => {
    let event = "client_message";
    try {
      const parsed = JSON.parse(message.toString());
      if (parsed && typeof parsed.event === "string") {
        event = parsed.event.slice(0, 80);
      }
    } catch {
      event = "client_message";
    }
    broadcast(event);
  });

  socket.on("close", () => {
    clients.delete(socket);
    broadcast("client_disconnected");
  });

  socket.on("error", () => clients.delete(socket));
});

const heartbeat = setInterval(() => broadcast("heartbeat"), HEARTBEAT_MS);

server.listen(PORT, HOST, () => {
  process.stdout.write(`War Ticket WebSocket listening on ${HOST}:${PORT}\n`);
});

function shutdown() {
  clearInterval(heartbeat);
  for (const client of clients) client.close();
  wss.close(() => server.close(() => process.exit(0)));
}
process.on("SIGINT", shutdown);
process.on("SIGTERM", shutdown);

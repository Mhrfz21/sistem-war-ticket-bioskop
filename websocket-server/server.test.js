const test = require("node:test");
const assert = require("node:assert/strict");
const { spawn } = require("node:child_process");
const path = require("node:path");
const WebSocket = require("ws");

const PORT = 18765;
const BASE = `http://127.0.0.1:${PORT}`;
const WS_URL = `ws://127.0.0.1:${PORT}`;

function waitForMessage(socket, predicate, timeout = 8000) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("WebSocket message timeout")), timeout);
    const handler = (raw) => {
      const message = JSON.parse(raw.toString());
      if (!predicate(message)) return;
      clearTimeout(timer);
      socket.off("message", handler);
      resolve(message);
    };
    socket.on("message", handler);
  });
}

async function waitForHealth() {
  for (let attempt = 0; attempt < 40; attempt += 1) {
    try {
      const response = await fetch(`${BASE}/health`);
      if (response.ok) return;
    } catch {}
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw new Error("WebSocket server did not start");
}

test("two clients receive online count, disconnect event, and heartbeat", {
  timeout: 20000
}, async () => {
  const serverPath = path.join(__dirname, "server.js");
  const serverProcess = spawn(process.execPath, [serverPath], {
    env: { ...process.env, WS_HOST: "127.0.0.1", WS_PORT: String(PORT) },
    stdio: "ignore"
  });

  let first;
  let second;
  try {
    await waitForHealth();

    first = new WebSocket(WS_URL);
    const firstConnectedPromise = waitForMessage(
      first,
      (event) => event.event === "client_connected" && event.online_count === 1
    );
    const firstOpenPromise = new Promise((resolve, reject) => {
      first.once("open", resolve);
      first.once("error", reject);
    });
    const [firstConnected] = await Promise.all([
      firstConnectedPromise,
      firstOpenPromise
    ]);
    assert.equal(firstConnected.online_count, 1);

    const firstSeesSecond = waitForMessage(
      first,
      (event) => event.event === "client_connected" && event.online_count === 2
    );
    second = new WebSocket(WS_URL);
    const secondConnectedPromise = waitForMessage(
      second,
      (event) => event.event === "client_connected" && event.online_count === 2
    );
    const secondOpenPromise = new Promise((resolve, reject) => {
      second.once("open", resolve);
      second.once("error", reject);
    });
    const [secondConnected] = await Promise.all([
      secondConnectedPromise,
      secondOpenPromise
    ]);
    assert.equal(secondConnected.online_count, 2);
    assert.equal((await firstSeesSecond).online_count, 2);

    const heartbeat = await waitForMessage(
      first,
      (event) => event.event === "heartbeat" && event.online_count === 2,
      7000
    );
    assert.equal(heartbeat.online_count, 2);
    assert.ok(heartbeat.timestamp);

    const disconnected = waitForMessage(
      first,
      (event) => event.event === "client_disconnected" && event.online_count === 1
    );
    second.close();
    await disconnected;
  } finally {
    if (second && second.readyState !== WebSocket.CLOSED) second.terminate();
    if (first && first.readyState !== WebSocket.CLOSED) first.terminate();
    serverProcess.kill();
  }
});

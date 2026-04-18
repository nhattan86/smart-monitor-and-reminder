/** WebSocket client with automatic exponential-backoff reconnect. */

const INITIAL_DELAY_MS = 1000;
const MAX_DELAY_MS = 30_000;

export function createWsClient({ onMessage, onStatusChange }) {
  let ws = null;
  let delay = INITIAL_DELAY_MS;
  let stopped = false;

  function connect() {
    if (stopped) return;
    const url = `ws://${window.location.host}/ws`;
    onStatusChange('reconnecting');
    ws = new WebSocket(url);

    ws.addEventListener('open', () => {
      delay = INITIAL_DELAY_MS;
      onStatusChange('connected');
    });

    ws.addEventListener('message', ({ data }) => {
      try {
        onMessage(JSON.parse(data));
      } catch { /* skip malformed */ }
    });

    ws.addEventListener('close', () => {
      onStatusChange('disconnected');
      if (!stopped) {
        setTimeout(connect, delay);
        delay = Math.min(delay * 2, MAX_DELAY_MS);
      }
    });

    ws.addEventListener('error', () => ws.close());
  }

  function stop() {
    stopped = true;
    ws?.close();
  }

  connect();
  return { stop };
}

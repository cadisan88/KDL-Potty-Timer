// Shared by the main screen and the kid screen: live timer state from the desktop app.
let state = null, receivedAt = 0;
const stateListeners = [];

function applyState(next) {
  const before = state;
  state = next;
  receivedAt = performance.now();
  stateListeners.forEach(listen => listen(state, before));
}

function secondsLeft() {
  if (!state) return 0;
  if (state.status !== 'running') return state.remaining;
  return Math.max(0, state.remaining - (performance.now() - receivedAt) / 1000);
}

function connect(onOnline, screen = '') {
  let source, lastMessage = 0;
  const open = () => {
    source?.close();
    lastMessage = performance.now();
    source = new EventSource('/api/events' + screen);
    source.onmessage = event => { lastMessage = performance.now(); onOnline(true); applyState(JSON.parse(event.data)); };
    source.onerror = () => onOnline(false);
  };
  open();
  // The app writes at least every 10 seconds; silence means the connection died without telling us.
  setInterval(() => {
    const quiet = performance.now() - lastMessage;
    if (quiet > 15000) { onOnline(false); open(); }
    else if (source.readyState === EventSource.CLOSED && quiet > 3000) open();
  }, 3000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) open(); });
}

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

// The character's picture. The address holds the whole look, so it changes whenever the look does.
const characterSrc = (pose, look) => '/character/' + pose + '.svg?' + new URLSearchParams(look);
function showCharacter(img, pose, look) {
  const src = characterSrc(pose, look);
  if (img.getAttribute('src') !== src) img.src = src;
}
// Fetch every pose ahead of time, so the picture is there the moment it is needed.
let ahead = [];
stateListeners.push(now => {
  if (ahead[0]?.getAttribute('src') === characterSrc('wait', now.character)) return;
  ahead = ['wait', 'go', 'yay'].map(pose => { const img = new Image(); showCharacter(img, pose, now.character); return img; });
});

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

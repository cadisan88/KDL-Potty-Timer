const TEXT = {
  en: {timer:'Timer',log:'Log',settings:'Settings',offline:'Lost connection to the computer. Trying again…',soundOn:'🔊 Tap to turn on sound on this device',
    start:'Start',resume:'Continue',stop:'Stop',restart:'Restart',went:'We went!',kid:'Kid screen',kidClose:'Close kid screen',every:'Potty time every',min:'minutes',
    running:'until potty time',snoozed:'snoozing',ready:'ready',paused:'stopped',pottyTime:'Potty time!',snooze:'5 more min',
    add:'Add to the log',today:'Today',week:'Last 7 days',when:'Time of day',successes:'Potty',accidents:'Accidents',
    pee:'💧 Pee',poop:'💩 Poop',both:'💧💩 Both',nothing:'Nothing yet',accident:'Accident',skip:'Skip',how:'How did it go?',undo:'Undo',
    noStars:'No stars yet today',last:'Last potty: ',never:'No potty recorded this week',saved:'Saved',star:'⭐ A star!',
    export:'Export to Excel (CSV)',clear:'Delete the log',clearAsk:'Delete every entry in the log? This cannot be undone.',keep:'Keep it',
    record:"Record your child's voice",recHelp:'Press Record and let your child say something like “Potty time!” You have 15 seconds.',recNow:'Recording… {s} of 15 seconds',
    recReady:'Listen to it. If you like it, use it as the alarm.',recNone:'No voice was heard. Check the microphone and try again.',rec:'● Record',recStop:'■ Finish',recAgain:'● Record again',
    listen:'▶ Listen',useVoice:'Use as alarm',voiceSaved:'Saved. This voice is now the alarm.',noMic:'The microphone is not available. Check Windows Settings > Privacy > Microphone.',
    sound:'Alarm sound',soundDefault:'Chime',soundVoice:"Your child's voice",soundFile:'Sound file',volume:'Volume on this computer',test:'▶ Test',choose:'Choose a file…',
    fileBad:'That file could not be played. Try an MP3, WAV or M4A file.',fileOk:'Saved. This file is now the alarm.',
    phones:'Phones and tablets',allowPhones:'Allow control from devices on my WiFi',phoneHelp:'Scan with a phone on the same WiFi. If Windows asks, allow access on private networks.',
    devices:'Connected devices: ',port:'Port',portSaved:'Saved. Close and reopen the app to use the new port.',
    nestHelp:'Shows your character, the countdown and big buttons on your Nest Hub. Tap its screen once after it opens, so the alarm can play there.',nestFind:'Find',nestFinding:'Looking…',nestNone:'No Nest Hub found',nestPick:'Choose a Nest Hub',nestOn:'Show the Kid Screen on it',nestShow:'Show on Nest Hub',nestShown:'✓ On the Nest Hub',nestOpening:'Opening…',nestReplace:'Replace what’s playing?',
    nest:{off:'',remoteOff:'Turn on “Allow control from devices on my WiFi” first.',connecting:'Connecting…',opening:'Opening the Kid Screen…',showing:'✓ On the Nest Hub now',alarm:'The alarm is ringing on the Nest Hub',busy:'The Nest Hub is busy with something else. The Kid Screen will come back when it is free.',waiting:'The Kid Screen will be back on the Nest Hub in a moment.',
      missing:'The Nest Hub isn’t answering. Is it on, and on this WiFi? Trying again every minute.',stuck:'The Nest Hub isn’t taking commands. Reboot it in the Google Home app, or unplug it for 10 seconds. Trying again every minute.',unreachable:'The Nest Hub couldn’t open the page from this computer. Check that Windows Firewall allows KDL Potty Timer, then try again.',error:'Something went wrong with the Nest Hub. Trying again in a minute.'},
    computer:'This computer',awake:'Keep the computer awake while the timer runs',autostart:'Open when Windows starts',openLog:'Open the problem log folder',tray:'“Minimize to tray” and the window’s X keep the timer running next to the Windows clock. Click the fox icon there to come back. “Close app” stops everything.',toTray:'Minimize to tray',quit:'Close app',quitAsk:'Close the app?',quitNote:'The timer will stop, and it will not ring on this computer or on phones.',quitNo:'Keep it open',
    character:'Character',look:{animal:'Animal',fox:'Fox',bear:'Bear',bunny:'Bunny',penguin:'Penguin',dog:'Dog',cat:'Cat',gender:'Girl or boy',girl:'Girl',boy:'Boy',
      top:'Clothes',tshirt:'T-shirt',shirt:'Shirt',shortdress:'Short dress',longdress:'Long dress',bottom:'Bottom',pants:'Pants',shorts:'Shorts',skirt:'Skirt',
      head:'On the head',none:'Nothing',hairbow:'Hair bow',cap:'Baseball cap',hat:'Hat',headband:'Headband',glasses:'Glasses',bow:'Bow',color:'color',
      teal:'Teal',blue:'Blue',purple:'Purple',pink:'Pink',red:'Red',yellow:'Yellow',green:'Green',white:'White'},
    failed:'That did not work. Try again.',ago:' ago',h:' h ',m:' min',
    blocks:['6–9 am','9 am–12','12–3 pm','3–6 pm','6–9 pm','Night']},
  es: {timer:'Reloj',log:'Registro',settings:'Ajustes',offline:'Se perdió la conexión con la computadora. Intentando de nuevo…',soundOn:'🔊 Toca para activar el sonido en este dispositivo',
    start:'Iniciar',resume:'Continuar',stop:'Parar',restart:'Reiniciar',went:'¡Ya fuimos!',kid:'Pantalla infantil',kidClose:'Cerrar pantalla infantil',every:'Ir al baño cada',min:'minutos',
    running:'para ir al baño',snoozed:'esperando un poco',ready:'listo',paused:'detenido',pottyTime:'¡Hora de ir al baño!',snooze:'5 min más',
    add:'Agregar al registro',today:'Hoy',week:'Últimos 7 días',when:'Hora del día',successes:'Baño',accidents:'Accidentes',
    pee:'💧 Pipí',poop:'💩 Popó',both:'💧💩 Ambos',nothing:'Nada todavía',accident:'Accidente',skip:'Omitir',how:'¿Cómo nos fue?',undo:'Deshacer',
    noStars:'Todavía no hay estrellas hoy',last:'Última vez: ',never:'Nada registrado esta semana',saved:'Guardado',star:'⭐ ¡Una estrella!',
    export:'Exportar a Excel (CSV)',clear:'Borrar el registro',clearAsk:'¿Borrar todo el registro? No se puede deshacer.',keep:'Conservar',
    record:'Graba la voz de tu peque',recHelp:'Presiona Grabar y deja que diga algo como «¡Hora de ir al baño!». Tienes 15 segundos.',recNow:'Grabando… {s} de 15 segundos',
    recReady:'Escúchala. Si te gusta, úsala como alarma.',recNone:'No se oyó ninguna voz. Revisa el micrófono e intenta de nuevo.',rec:'● Grabar',recStop:'■ Terminar',recAgain:'● Grabar otra vez',
    listen:'▶ Escuchar',useVoice:'Usar como alarma',voiceSaved:'Guardada. Esta voz es ahora la alarma.',noMic:'El micrófono no está disponible. Revisa Configuración de Windows > Privacidad > Micrófono.',
    sound:'Sonido de la alarma',soundDefault:'Campanitas',soundVoice:'La voz de tu peque',soundFile:'Archivo de sonido',volume:'Volumen en esta computadora',test:'▶ Probar',choose:'Elegir archivo…',
    fileBad:'No se pudo reproducir ese archivo. Prueba con MP3, WAV o M4A.',fileOk:'Guardado. Este archivo es ahora la alarma.',
    phones:'Teléfonos y tabletas',allowPhones:'Permitir el control desde dispositivos en mi WiFi',phoneHelp:'Escanea con un teléfono en el mismo WiFi. Si Windows pregunta, permite el acceso en redes privadas.',
    devices:'Dispositivos conectados: ',port:'Puerto',portSaved:'Guardado. Cierra y abre la aplicación para usar el nuevo puerto.',
    nestHelp:'Muestra a tu personaje, la cuenta y botones grandes en tu Nest Hub. Toca su pantalla una vez cuando se abra, para que la alarma pueda sonar ahí.',nestFind:'Buscar',nestFinding:'Buscando…',nestNone:'No se encontró ningún Nest Hub',nestPick:'Elige un Nest Hub',nestOn:'Mostrar ahí la pantalla infantil',nestShow:'Mostrar en el Nest Hub',nestShown:'✓ En el Nest Hub',nestOpening:'Abriendo…',nestReplace:'¿Reemplazar lo que suena?',
    nest:{off:'',remoteOff:'Primero activa «Permitir control desde dispositivos de mi WiFi».',connecting:'Conectando…',opening:'Abriendo la pantalla infantil…',showing:'✓ Ya está en el Nest Hub',alarm:'La alarma está sonando en el Nest Hub',busy:'El Nest Hub está ocupado con otra cosa. La pantalla infantil volverá cuando esté libre.',waiting:'La pantalla infantil volverá al Nest Hub en un momento.',
      missing:'El Nest Hub no responde. ¿Está encendido y en este WiFi? Se intenta de nuevo cada minuto.',stuck:'El Nest Hub no acepta órdenes. Reinícialo en la app Google Home o desconéctalo 10 segundos. Se intenta de nuevo cada minuto.',unreachable:'El Nest Hub no pudo abrir la página de esta computadora. Revisa que el Firewall de Windows permita KDL Potty Timer e intenta de nuevo.',error:'Algo falló con el Nest Hub. Se intenta de nuevo en un minuto.'},
    computer:'Esta computadora',awake:'Mantener la computadora despierta mientras corre el reloj',autostart:'Abrir al iniciar Windows',openLog:'Abrir la carpeta del registro de problemas',tray:'«Minimizar a la bandeja» y la X de la ventana dejan el reloj funcionando junto a la hora de Windows. Haz clic en el zorrito para volver. «Cerrar la app» detiene todo.',toTray:'Minimizar a la bandeja',quit:'Cerrar la app',quitAsk:'¿Cerrar la app?',quitNote:'El reloj se detendrá y no sonará en esta computadora ni en los teléfonos.',quitNo:'Dejarla abierta',
    character:'Personaje',look:{animal:'Animal',fox:'Zorro',bear:'Oso',bunny:'Conejo',penguin:'Pingüino',dog:'Perro',cat:'Gato',gender:'Niña o niño',girl:'Niña',boy:'Niño',
      top:'Ropa',tshirt:'Camiseta',shirt:'Camisa',shortdress:'Vestido corto',longdress:'Vestido largo',bottom:'Parte de abajo',pants:'Pantalón',shorts:'Shorts',skirt:'Falda',
      head:'En la cabeza',none:'Nada',hairbow:'Moño de pelo',cap:'Gorra',hat:'Sombrero',headband:'Diadema',glasses:'Lentes',bow:'Moño',color:'color',
      teal:'Turquesa',blue:'Azul',purple:'Morado',pink:'Rosa',red:'Rojo',yellow:'Amarillo',green:'Verde',white:'Blanco'},
    failed:'No funcionó. Intenta de nuevo.',ago:'',h:' h ',m:' min',
    blocks:['6–9 am','9 am–12','12–3 pm','3–6 pm','6–9 pm','Noche']}};
const QUICK = [15, 30, 45, 60], KINDS = ['pee', 'poop', 'both', 'nothing', 'accident'], GOOD = ['pee', 'poop', 'both'];
const $ = id => document.getElementById(id);
const stored = key => { try { return localStorage.getItem(key); } catch { return null; } };
let lang = stored('lang') || (navigator.language.startsWith('es') ? 'es' : 'en');
let entries = [], settings = null, recording = null, soundReady = false;
const t = key => TEXT[lang][key];

function toast(message) {
  $('toast').textContent = message;
  $('toast').hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => $('toast').hidden = true, 3500);
}

async function api(path, body, method) {
  const response = await fetch('/api/' + path, body === undefined && !method ? {} :
    {method: method || 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body ?? {})});
  if (!response.ok) throw Object.assign(new Error('failed'), {status: response.status});
  return response.json();
}
// Runs an action from a button and tells the person if it failed.
const act = work => async event => { try { await work(event); } catch { toast(t('failed')); } };
const command = async name => applyState(await api(name, {}));

// ---- Timer ----------------------------------------------------------------
function draw() {
  if (!state) return;
  const left = secondsLeft(), whole = Math.ceil(left);
  const hours = Math.floor(whole / 3600), two = n => String(n).padStart(2, '0');
  $('clock').textContent = (hours ? hours + ':' : '') + two(Math.floor(whole % 3600 / 60)) + ':' + two(whole % 60);
  $('arc').style.strokeDashoffset = 100 - 100 * left / state.total;
}

function showState(now, before) {
  const running = now.status === 'running', full = now.remaining >= now.total;
  document.body.classList.toggle('paused', now.status === 'stopped');
  $('status').textContent = t(running ? (now.snoozed ? 'snoozed' : 'running') : full ? 'ready' : 'paused');
  $('kid').textContent = t(now.local && now.kidOpen ? 'kidClose' : 'kid');
  $('startStop').textContent = t(running ? 'stop' : full ? 'start' : 'resume');
  if (document.activeElement !== $('minutes')) $('minutes').value = now.minutes;
  $('quick').childNodes.forEach(b => b.setAttribute('aria-pressed', b.value == now.minutes));
  showCharacter($('character'), 'go', now.character);
  $('alarm').hidden = now.status !== 'ringing';
  if (now.status === 'ringing') { $('logDialog').close(); $('clearDialog').close(); if (before?.status !== 'ringing') $('alarmDone').focus(); }
  document.querySelector('[data-tab=settings]').hidden = $('logTools').hidden = $('appButtons').hidden = !now.local;
  $('soundOn').hidden = now.local || soundReady;
  $('devices').textContent = t('devices') + now.devices;
  $('nestState').textContent = t('nest')[now.nest];
  showNest();
  if (now.logVersion !== before?.logVersion) loadLog();
  if (!now.local && soundReady) { if (now.soundVersion !== loadedSound) loadSound(); ring(); }
  draw();
}

// "Show on Nest Hub". If the Hub is playing something, a second tap within 5 seconds confirms replacing it.
let replaceAskedAt = 0;
function showNest() {
  const now = state.nest, opening = now === 'connecting' || now === 'opening', shown = now === 'showing';
  if (now !== 'busy') replaceAskedAt = 0;
  $('nestBox').hidden = now === 'off' || now === 'remoteOff';
  $('nestShow').disabled = opening || shown || now === 'alarm';
  $('nestShow').classList.toggle('main', replaceAskedAt > 0);
  $('nestShow').textContent = t(shown ? 'nestShown' : opening ? 'nestOpening' : replaceAskedAt ? 'nestReplace' : 'nestShow');
  $('nestWhy').textContent = shown || opening ? '' : t('nest')[now];
}
$('nestShow').onclick = act(async () => {
  const waited = performance.now() - replaceAskedAt;
  if (state.nest === 'busy' && !replaceAskedAt) {
    const asked = replaceAskedAt = performance.now();
    setTimeout(() => { if (replaceAskedAt === asked) { replaceAskedAt = 0; showNest(); } }, 5000);
    return showNest();
  }
  if (replaceAskedAt && waited < 500) return;  // an accidental double tap is not a yes
  const replace = replaceAskedAt > 0;
  replaceAskedAt = 0;
  showNest();
  await api('nest/show', {replace});
});

const setMinutes = async value => {
  const minutes = Math.min(180, Math.max(1, Math.round(Number(value)) || 30));
  $('minutes').value = minutes;
  applyState(await api('time', {minutes}));
};

// ---- Sound on phones --------------------------------------------------------
// One <audio> element is reused: after a tap, browsers let that same element play later by itself.
const audio = new Audio();
let loadedSound = -1;
audio.loop = true;
async function loadSound() {
  const version = loadedSound = state.soundVersion;
  try {
    const response = await fetch('/api/sound');
    if (!response.ok) throw new Error('sound');
    const url = URL.createObjectURL(await response.blob());
    if (version !== loadedSound) return URL.revokeObjectURL(url);
    if (audio.src) URL.revokeObjectURL(audio.src);
    audio.src = url;
  } catch { loadedSound = -1; }
}
function ring() {
  if (state.status === 'ringing') { if (audio.paused) audio.play().catch(() => { soundReady = false; $('soundOn').hidden = false; }); }
  else if (!audio.paused && !audio.trying) { audio.pause(); audio.currentTime = 0; }
}
$('soundOn').onclick = act(async () => {
  audio.trying = true;               // let the person hear it once as confirmation
  try {
    if (loadedSound !== state.soundVersion) await loadSound();
    await audio.play();
    soundReady = true;
    $('soundOn').hidden = true;
    setTimeout(() => { audio.trying = false; ring(); }, 1500);
  } catch (error) { audio.trying = false; throw error; }
});

// ---- Log ------------------------------------------------------------------
async function loadLog() { try { entries = await api('log'); showLog(); } catch { /* the next update retries */ } }

const block = date => { const h = date.getHours(); return h < 6 || h >= 21 ? 5 : Math.floor((h - 6) / 3); };
function showLog() {
  const midnight = new Date(); midnight.setHours(0, 0, 0, 0);
  const weekStart = new Date(midnight); weekStart.setDate(weekStart.getDate() - 6);
  const today = entries.filter(e => e.ts * 1000 >= midnight);
  const stars = today.filter(e => GOOD.includes(e.kind)).length;
  $('stars').textContent = '★'.repeat(stars);
  const last = entries.find(e => GOOD.includes(e.kind));
  const minutes = last ? Math.max(0, Math.floor((Date.now() / 1000 - last.ts) / 60)) : 0;
  const ago = (lang === 'es' ? 'hace ' : '') + (minutes >= 60 ? Math.floor(minutes / 60) + t('h') : '') + minutes % 60 + t('m') + t('ago');
  $('last').textContent = (stars ? '' : t('noStars') + '. ') + (last ? t('last') + ago : t('never'));
  $('entries').replaceChildren(...today.map(entry => {
    const li = document.createElement('li'), time = document.createElement('time'), what = document.createElement('span'), undo = document.createElement('button');
    time.textContent = new Date(entry.ts * 1000).toLocaleTimeString(lang, {hour: 'numeric', minute: '2-digit'});
    what.textContent = t(entry.kind);
    undo.textContent = t('undo');
    undo.onclick = act(() => api('log/' + entry.id, {}, 'DELETE'));
    li.append(time, what, undo);
    return li;
  }));
  const count = t('blocks').map(() => [0, 0]);
  entries.filter(e => e.ts * 1000 >= weekStart).forEach(e => {
    if (GOOD.includes(e.kind)) count[block(new Date(e.ts * 1000))][0]++;
    if (e.kind === 'accident') count[block(new Date(e.ts * 1000))][1]++;
  });
  $('week').replaceChildren(...count.map(([good, bad], i) => {
    const row = document.createElement('tr');
    [t('blocks')[i], good || '–', bad || '–'].forEach((value, col) => { const cell = row.insertCell(); cell.textContent = value; if (col) cell.className = 'n'; });
    return row;
  }));
}

function buildKinds() {
  document.querySelectorAll('[data-kinds]').forEach(box => {
    const inDialog = box.dataset.kinds === 'dialog';
    box.replaceChildren(...[...KINDS, ...(inDialog ? ['skip'] : [])].map(kind => {
      const button = document.createElement('button');
      button.textContent = t(kind);
      if (kind === 'skip') button.className = 'wide';
      button.onclick = act(async () => {
        if (kind !== 'skip') { await api('log', {kind}); toast(t(GOOD.includes(kind) ? 'star' : 'saved')); }
        if (inDialog) $('logDialog').close();
      });
      return button;
    }));
  });
}
const went = act(async () => { await command('done'); $('logDialog').showModal(); });

// ---- Character (desktop only) ---------------------------------------------
// The colours of character.COLORS; a test keeps the two equal.
const COLORS = {teal: '#2FA7A0', blue: '#3D7CC9', purple: '#6A3FA6', pink: '#EC5A94', red: '#D8433B', yellow: '#F2B632', green: '#4F9E4A', white: '#FFF8EE'};
// One entry per group of choices. `color` names the look's key for the colour row under it.
const CHOICES = [
  {key: 'animal', options: ['fox', 'bear', 'bunny', 'penguin', 'dog', 'cat'], pictures: true},
  {key: 'gender', options: ['girl', 'boy']},
  {key: 'top', options: ['tshirt', 'shirt', 'shortdress', 'longdress'], color: 'topColor'},
  {key: 'bottom', options: ['pants', 'shorts', 'skirt'], color: 'bottomColor'},
  {key: 'head', options: ['none', 'hairbow', 'cap', 'hat', 'headband'], color: 'headColor'},
  {key: 'glasses', options: ['glasses'], toggle: true, color: 'glassesColor'},
  {key: 'bow', options: ['bow'], toggle: true, color: 'bowColor'}];
// `look` is what is shown and wanted, `savedLook` what the app has stored. `edits` counts taps and completed saves.
let look = null, savedLook = null, saving = false, edits = 0;
const lookLabels = [], lookUpdates = [];

function buildLook() {
  const make = (tag, className, parent) => { const el = document.createElement(tag); el.className = className; parent.append(el); return el; };
  const button = (parent, className, key, value) => {
    const b = make('button', className, parent);
    b.type = 'button';
    b.onclick = () => choose(key, look?.[key] === value && (key === 'glasses' || key === 'bow') ? 'none' : value);
    lookUpdates.push(() => b.setAttribute('aria-pressed', look[key] === value));
    return b;
  };
  CHOICES.forEach(({key, options, color, pictures, toggle}) => {
    const box = make('div', 'choice', $('lookCard'));
    box.id = 'choose-' + key;
    if (!toggle) { const title = make('h3', '', box); lookLabels.push(() => title.textContent = t('look')[key]); }
    const group = make('div', 'options ' + key, box);
    group.setAttribute('role', 'group');
    lookLabels.push(() => group.setAttribute('aria-label', t('look')[key]));
    options.forEach(value => {
      const b = button(group, toggle ? 'toggle' : pictures ? 'animal' : '', key, value);
      if (pictures) {
        const img = make('img', '', b);
        img.alt = '';
        lookUpdates.push(() => showCharacter(img, 'wait', {...look, [key]: value}));
      }
      const name = make('span', '', b);
      lookLabels.push(() => name.textContent = t('look')[value]);
    });
    if (!color) return;
    const row = make('div', 'swatches', box);
    row.setAttribute('role', 'group');
    lookLabels.push(() => row.setAttribute('aria-label', t('look')[key] + ': ' + t('look').color));
    Object.entries(COLORS).forEach(([value, hex]) => {
      const b = button(row, 'swatch ' + value, color, value);
      b.style.setProperty('--swatch', hex);
      lookLabels.push(() => b.title = b.ariaLabel = t('look')[value]);
    });
    lookUpdates.push(() => row.hidden = look[key] === 'none');
  });
  lookUpdates.push(() => $('choose-bottom').hidden = look.top.endsWith('dress'));
  lookUpdates.push(() => ['wait', 'go', 'yay'].forEach((pose, i) => showCharacter(document.querySelectorAll('.preview img')[i], pose, look)));
}
const showLook = () => { if (look) lookUpdates.forEach(update => update()); };

function choose(key, value) {
  if (!look || look[key] === value) return;
  look = {...look, [key]: value};
  edits++;
  showLook();
  saveLook();
}
// Saves go one after another, each with the whole latest look, so quick taps cannot overtake each other.
async function saveLook() {
  if (saving) return;  // the loop already running will send the newest look
  saving = true;
  try {
    while (look !== savedLook) {
      const sending = look;
      await api('settings', {character: sending});
      savedLook = sending;
      edits++;
    }
  } catch {
    look = savedLook;
    showLook();
    toast(t('failed'));
  } finally { saving = false; }
}

// ---- Settings (desktop only) ------------------------------------------------
async function loadSettings() {
  const editsBefore = edits;
  settings = await api('settings');
  // An answer from before the latest tap or save must not bring back the older look.
  if (!saving && edits === editsBefore) { look = savedLook = settings.character; showLook(); }
  document.querySelectorAll('[name=sound]').forEach(r => { r.checked = r.value === settings.sound; r.disabled = r.value === 'voice' ? !settings.hasVoice : r.value === 'file' && !settings.hasFile; });
  document.querySelectorAll('[data-setting]').forEach(c => c.checked = settings[c.dataset.setting]);
  $('fileName').textContent = t('soundFile') + (settings.fileName ? ': ' + settings.fileName : '');
  $('volume').value = settings.volume;
  $('port').value = settings.port;
  $('connect').hidden = !settings.remote;
  showHubs(settings.nestId ? [{id: settings.nestId, name: settings.nestName}] : []);
  $('url').textContent = settings.url;
  $('qr').src = '/api/qr.svg?' + encodeURIComponent(settings.url);
}
function showHubs(hubs) {
  const first = new Option(t(hubs.length ? 'nestPick' : 'nestNone'), '', false, !settings.nestId);
  first.disabled = true;
  if (!hubs.length && !settings.nestId) first.textContent = '—';
  $('nestPick').replaceChildren(first, ...hubs.map(hub => new Option(hub.name, hub.id, false, hub.id === settings.nestId)));
  $('nestOn').disabled = !settings.nestId;
}
$('nestFind').onclick = act(async () => {
  $('nestFind').disabled = true;
  $('nestFind').textContent = t('nestFinding');
  try {
    const {found} = await api('nest/find', {});
    if (!found.length) return toast(t('nestNone'));
    // One Hub at home: choose it straight away.
    if (!settings.nestId && found.length === 1) await change({nestName: found[0].name, nestId: found[0].id});
    showHubs(found.some(hub => hub.id === settings.nestId) || !settings.nestId ? found : [...found, {id: settings.nestId, name: settings.nestName}]);
  } finally { $('nestFind').disabled = false; $('nestFind').textContent = t('nestFind'); }
});
$('nestPick').onchange = act(() => change({nestName: $('nestPick').selectedOptions[0].text, nestId: $('nestPick').value}));
const change = async values => { try { await api('settings', values); } finally { await loadSettings(); } };

function showRecorder(mode, seconds = 0) {
  recording = mode;
  $('recHelp').textContent = {now: t('recNow').replace('{s}', Math.floor(seconds)), ready: t('recReady'), none: t('recNone')}[mode] || t('recHelp');
  $('rec').textContent = t(mode === 'now' ? 'recStop' : mode === 'ready' ? 'recAgain' : 'rec');
  $('levelBox').hidden = mode !== 'now';
  $('recReview').hidden = mode !== 'ready';
}
async function followRecording() {
  while (recording === 'now') {
    const now = await api('record');
    if (recording !== 'now') return;
    $('level').style.width = now.level * 100 + '%';
    showRecorder('now', now.seconds);
    if (now.full || !now.active) return finishRecording();
    await new Promise(done => setTimeout(done, 90));
  }
}
async function finishRecording() { recording = 'busy'; showRecorder((await api('record/stop', {})).heard ? 'ready' : 'none'); }
$('rec').onclick = act(async () => {
  if (recording === 'now') return finishRecording();
  try { await api('record/start', {}); } catch (error) { if (error.status === 503) return toast(t('noMic')); throw error; }
  showRecorder('now');
  followRecording().catch(() => showRecorder('none'));
});
$('recPlay').onclick = act(() => api('record/play', {}));
$('recSave').onclick = act(async () => { await api('record/save', {}); showRecorder(null); await loadSettings(); toast(t('voiceSaved')); });

// The browser engine decodes MP3/M4A; the app stores plain mono WAV.
async function toWav(file) {
  const RATE = 44100, decoded = await new OfflineAudioContext(1, 1, RATE).decodeAudioData(await file.arrayBuffer());
  const length = Math.min(decoded.length, RATE * 60), offline = new OfflineAudioContext(1, length, RATE);
  const source = offline.createBufferSource();
  source.buffer = decoded; source.connect(offline.destination); source.start();
  const samples = (await offline.startRendering()).getChannelData(0), view = new DataView(new ArrayBuffer(44 + length * 2));
  const word = (at, text) => [...text].forEach((c, i) => view.setUint8(at + i, c.charCodeAt(0)));
  word(0, 'RIFF'); view.setUint32(4, 36 + length * 2, true); word(8, 'WAVEfmt '); view.setUint32(16, 16, true);
  view.setUint16(20, 1, true); view.setUint16(22, 1, true); view.setUint32(24, RATE, true); view.setUint32(28, RATE * 2, true);
  view.setUint16(32, 2, true); view.setUint16(34, 16, true); word(36, 'data'); view.setUint32(40, length * 2, true);
  samples.forEach((s, i) => view.setInt16(44 + i * 2, Math.max(-1, Math.min(1, s)) * 32767, true));
  return view.buffer;
}
$('choose').onclick = () => $('file').click();
$('file').onchange = async () => {
  const file = $('file').files[0];
  $('file').value = '';
  if (!file) return;
  try {
    const response = await fetch('/api/sound/file', {method: 'POST', body: await toWav(file), headers: {'Content-Type': 'audio/wav', 'X-File-Name': encodeURIComponent(file.name)}});
    if (!response.ok) throw new Error('rejected');
    await loadSettings();
    toast(t('fileOk'));
  } catch { toast(t('fileBad')); }
};
document.querySelectorAll('[name=sound]').forEach(r => r.onchange = act(() => change({sound: r.value})));
document.querySelectorAll('[data-setting]').forEach(c => c.onchange = act(() => change({[c.dataset.setting]: c.checked})));
$('volume').onchange = act(async () => { await change({volume: Number($('volume').value)}); await api('sound/test', {}); });
$('test').onclick = act(() => api('sound/test', {}));
$('port').onchange = act(async () => { await change({port: Number($('port').value)}); toast(t('portSaved')); });
$('toTray').onclick = act(() => api('hide', {}));
$('quit').onclick = act(() => state.status === 'stopped' ? api('quit', {}) : $('quitDialog').showModal());
$('quitNo').onclick = () => $('quitDialog').close();
$('quitYes').onclick = act(() => api('quit', {}));
$('openLog').onclick = act(() => api('open-log', {}));
$('export').onclick = () => { location.href = '/api/log.csv'; };
$('clear').onclick = () => $('clearDialog').showModal();
$('clearNo').onclick = () => $('clearDialog').close();
$('clearYes').onclick = act(async () => { await api('log/clear', {}); $('clearDialog').close(); });

// ---- Buttons and language -----------------------------------------------------
$('startStop').onclick = act(() => command(state.status === 'running' ? 'stop' : 'start'));
$('restart').onclick = $('alarmRestart').onclick = act(() => command('restart'));
$('alarmStop').onclick = act(() => command('stop'));
$('snooze').onclick = act(() => command('snooze'));
$('went').onclick = $('alarmDone').onclick = went;
$('less').onclick = act(() => setMinutes(state.minutes - 5));
$('more').onclick = act(() => setMinutes(state.minutes < 5 ? 5 : state.minutes + 5));
$('minutes').onchange = act(() => setMinutes($('minutes').value));
$('kid').onclick = act(() => state.local ? api('kid', {open: !state.kidOpen}) : void (location.href = '/kid'));
QUICK.forEach(minutes => { const b = document.createElement('button'); b.textContent = b.value = minutes; b.onclick = act(() => setMinutes(minutes)); $('quick').append(b); });

document.querySelectorAll('[data-tab]').forEach(tab => tab.onclick = () => {
  document.querySelectorAll('[data-tab]').forEach(other => {
    other.setAttribute('aria-selected', other === tab);
    $('tab-' + other.dataset.tab).hidden = other !== tab;
  });
  if (tab.dataset.tab === 'settings') loadSettings().catch(() => toast(t('failed')));
  if (tab.dataset.tab === 'log') loadLog();
});

function setLanguage(next) {
  lang = document.documentElement.lang = next;
  try { localStorage.setItem('lang', lang); } catch { /* private browsing */ }
  document.querySelectorAll('[data-t]').forEach(el => el.textContent = t(el.dataset.t));
  $('lang').textContent = lang === 'en' ? 'Español' : 'English';
  buildKinds(); showLog();
  lookLabels.forEach(label => label());
  if (recording !== 'now') showRecorder(recording);
  if (settings) loadSettings();
  if (state) showState(state, state);
}
$('lang').onclick = () => setLanguage(lang === 'en' ? 'es' : 'en');

stateListeners.push(showState);
buildLook();
setLanguage(lang);
connect(online => $('offline').hidden = online);
setInterval(draw, 200);
setInterval(showLog, 60000);

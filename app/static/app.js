const form = document.getElementById("settings-form");
const statusBox = document.getElementById("status");
const archiveBox = document.getElementById("archive");
const player = document.getElementById("live-player");
const liveHint = document.getElementById("live-hint");
const detectionCard = document.getElementById("last-detection-card");
const detectionPhoto = document.getElementById("detection-photo");
const detectionName = document.getElementById("detection-name");
const detectionAliases = document.getElementById("detection-aliases");
const detectionStory = document.getElementById("detection-story");

let hlsPlayer = null;
let currentLiveUrl = null;

const defaultDetection = {
  polish: "Brak potwierdzonego gatunku",
  english: "Waiting for confirmed match",
  latin: "BirdNET pending",
  story:
    "Gdy BirdNET potwierdzi nagranie, tutaj pojawi sie nazwa polska, angielska, lacinska i krotka notka o tym ptaku.",
  photo:
    "https://images.pexels.com/photos/15004025/pexels-photo-15004025.jpeg?auto=compress&cs=tinysrgb&w=800",
};

const speciesCatalog = [
  {
    match: ["great tit", "parus major", "bogatka"],
    polish: "Bogatka",
    english: "Great Tit",
    latin: "Parus major",
    story:
      "Jedna z najczestszych sikor w Polsce. Smiala, glosna i bardzo regularnie wpada do ogrodow oraz karmnikow, zwykle wtedy, gdy wokol zaczyna sie ruch.",
    photo:
      "https://images.pexels.com/photos/1649382/pexels-photo-1649382.jpeg?auto=compress&cs=tinysrgb&w=800",
  },
  {
    match: ["eurasian blue tit", "blue tit", "cyanistes caeruleus", "modraszka"],
    polish: "Modraszka",
    english: "Eurasian Blue Tit",
    latin: "Cyanistes caeruleus",
    story:
      "Mala i bardzo ruchliwa sikora. W Polsce czesto patroluje cienkie galezie i karmniki, pojawiajac sie na chwile, ale zwykle kilka razy pod rzad.",
    photo:
      "https://images.pexels.com/photos/7214308/pexels-photo-7214308.jpeg?auto=compress&cs=tinysrgb&w=800",
  },
  {
    match: ["european robin", "robin", "erithacus rubecula", "rudzik"],
    polish: "Rudzik",
    english: "European Robin",
    latin: "Erithacus rubecula",
    story:
      "Niewielki ptak z rdzawym przodem. W polskich ogrodach lubi spokojniejsze zakatki i potrafi dlugo odzywac sie z jednego, dobrze wybranego miejsca.",
    photo:
      "https://images.pexels.com/photos/326900/pexels-photo-326900.jpeg?auto=compress&cs=tinysrgb&w=800",
  },
  {
    match: ["common blackbird", "turdus merula", "kos"],
    polish: "Kos",
    english: "Common Blackbird",
    latin: "Turdus merula",
    story:
      "Bardzo czesty mieszkaniec polskich osiedli, ogrodow i parkow. Najlatwiej rozpoznac go po melodyjnym spiewie o swicie i szybkim buszowaniu przy ziemi.",
    photo:
      "https://images.pexels.com/photos/751689/pexels-photo-751689.jpeg?auto=compress&cs=tinysrgb&w=800",
  },
  {
    match: ["eurasian tree sparrow", "passer montanus", "mazurek"],
    polish: "Mazurek",
    english: "Eurasian Tree Sparrow",
    latin: "Passer montanus",
    story:
      "Bardzo swojski gosc przy zabudowaniach i w ogrodach. W Polsce czesto pojawia sie przy karmnikach malymi grupami i szybko podnosi poziom ruchu w kadrze.",
    photo:
      "https://images.pexels.com/photos/2662434/pexels-photo-2662434.jpeg?auto=compress&cs=tinysrgb&w=800",
  },
];

function normalizeSpeciesName(value) {
  return (value ?? "").toLowerCase().replace(/\s+/g, " ").trim();
}

function getSpeciesDetails(speciesName) {
  const normalized = normalizeSpeciesName(speciesName);
  if (!normalized) {
    return defaultDetection;
  }

  const knownSpecies = speciesCatalog.find((item) =>
    item.match.some((alias) => normalized.includes(alias))
  );

  if (knownSpecies) {
    return knownSpecies;
  }

  return {
    polish: speciesName,
    english: speciesName,
    latin: "Brak lokalnej karty gatunku",
    story:
      "To wykrycie zostalo zapisane, ale ten gatunek nie ma jeszcze dopisanego lokalnego opisu. Moge rozszerzyc slownik o kolejne ptaki typowe dla Twojej okolicy.",
    photo: defaultDetection.photo,
  };
}

function renderLastDetection(speciesName) {
  const details = getSpeciesDetails(speciesName);
  const isEmpty = !normalizeSpeciesName(speciesName);

  detectionCard.classList.toggle("detection-card-empty", isEmpty);
  detectionName.textContent = details.polish;
  detectionAliases.innerHTML = `${details.english} · <em>${details.latin}</em>`;
  detectionStory.textContent = details.story;
  detectionPhoto.src = details.photo;
  detectionPhoto.alt = `${details.polish} - zdjecie pogladowe`;
}

async function loadSettings() {
  const response = await fetch("/api/settings");
  const settings = await response.json();
  const input = form.elements.namedItem("camera_url");
  if (input) {
    input.value = settings.camera_url ?? "";
  }
}

async function saveSettings(event) {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(form).entries());

  const response = await fetch("/api/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    statusBox.textContent = "Nie udalo sie zapisac ustawien.";
    return;
  }

  statusBox.textContent = "Ustawienia zapisane. Restartuje pipeline kamery.";
  await refreshStatus();
  await loadLivePlayer();
}

async function refreshStatus() {
  const response = await fetch("/api/status");
  const status = await response.json();
  const lines = [
    `Pipeline: ${status.running ? "aktywny" : "zatrzymany"}`,
    `FFmpeg: ${status.ffmpeg_available ? "dostepny" : "brak binarki"}`,
    `BirdNET: ${status.identifier_ready ? "gotowy lokalnie" : "ladowanie modelu"}`,
    `Kamera: ${status.camera_connected ? "polaczona" : "brak polaczenia"}`,
    `Audio: ${status.audio_format}`,
  ];
  statusBox.innerHTML = lines.map((line) => `<div>${line}</div>`).join("");
  renderLastDetection(status.last_species);
}

async function refreshArchive() {
  const response = await fetch("/api/archive");
  const items = await response.json();
  if (!items.length) {
    archiveBox.innerHTML = "<div class='muted'>Brak wykrytych nagran.</div>";
    return;
  }

  archiveBox.innerHTML = items
    .map(
      (item) => `
    <article class="archive-item">
      <div>
        <strong>${item.species}</strong><br>
        <span class="muted">${new Date(item.detected_at).toLocaleString()}</span>
      </div>
      <div><span class="pill">Pewnosc ${Math.round(item.confidence * 100)}%</span></div>
      <div>RMS ${item.rms.toFixed(4)}</div>
      <audio controls preload="none" src="/api/archive/audio/${item.id}"></audio>
    </article>
  `
    )
    .join("");
}

async function loadLivePlayer() {
  const response = await fetch("/api/live");
  const live = await response.json();
  if (!live.available) {
    currentLiveUrl = null;
    if (hlsPlayer) {
      hlsPlayer.destroy();
      hlsPlayer = null;
    }
    player.removeAttribute("src");
    player.load();
    liveHint.textContent = "Manifest HLS jeszcze nie jest gotowy.";
    return;
  }

  if (live.url === currentLiveUrl) {
    return;
  }

  currentLiveUrl = live.url;
  liveHint.textContent = "";

  if (player.canPlayType("application/vnd.apple.mpegurl")) {
    player.src = live.url;
    player.load();
  } else if (window.Hls?.isSupported()) {
    if (hlsPlayer) {
      hlsPlayer.destroy();
    }
    hlsPlayer = new Hls();
    hlsPlayer.loadSource(live.url);
    hlsPlayer.attachMedia(player);
  } else {
    liveHint.textContent = "Ta przegladarka nie obsluguje HLS.";
  }
}

form.addEventListener("submit", saveSettings);

renderLastDetection(null);

loadSettings()
  .then(refreshStatus)
  .then(refreshArchive)
  .then(loadLivePlayer);

setInterval(refreshStatus, 5000);
setInterval(refreshArchive, 8000);
setInterval(loadLivePlayer, 10000);

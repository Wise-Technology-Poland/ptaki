const form = document.getElementById("settings-form");
const statusBox = document.getElementById("status");
const archiveBox = document.getElementById("archive");
const player = document.getElementById("live-player");
const liveHint = document.getElementById("live-hint");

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
    statusBox.textContent = "Nie udało się zapisać ustawień.";
    return;
  }

  statusBox.textContent = "Ustawienia zapisane. Restartuję pipeline kamery.";
  await refreshStatus();
  await loadLivePlayer();
}

async function refreshStatus() {
  const response = await fetch("/api/status");
  const status = await response.json();
  const lines = [
    `Pipeline: ${status.running ? "aktywny" : "zatrzymany"}`,
    `FFmpeg: ${status.ffmpeg_available ? "dostępny" : "brak binarki"}`,
    `BirdNET: ${status.identifier_ready ? "gotowy lokalnie" : "ładowanie modelu"}`,
    `Kamera: ${status.camera_connected ? "połączona" : "brak połączenia"}`,
    `Audio: ${status.audio_format}`,
    `Ostatni gatunek: ${status.last_species ?? "-"}`,
  ];
  statusBox.innerHTML = lines.map((line) => `<div>${line}</div>`).join("");
}

async function refreshArchive() {
  const response = await fetch("/api/archive");
  const items = await response.json();
  if (!items.length) {
    archiveBox.innerHTML = "<div class='muted'>Brak wykrytych nagrań.</div>";
    return;
  }

  archiveBox.innerHTML = items.map((item) => `
    <article class="archive-item">
      <div>
        <strong>${item.species}</strong><br>
        <span class="muted">${new Date(item.detected_at).toLocaleString()}</span>
      </div>
      <div><span class="pill">Pewność ${Math.round(item.confidence * 100)}%</span></div>
      <div>RMS ${item.rms.toFixed(4)}</div>
      <audio controls preload="none" src="/api/archive/audio/${item.id}"></audio>
    </article>
  `).join("");
}

async function loadLivePlayer() {
  const response = await fetch("/api/live");
  const live = await response.json();
  if (!live.available) {
    liveHint.textContent = "Manifest HLS jeszcze nie jest gotowy.";
    return;
  }

  if (player.canPlayType("application/vnd.apple.mpegurl")) {
    player.src = live.url;
  } else if (window.Hls?.isSupported()) {
    const hls = new Hls();
    hls.loadSource(live.url);
    hls.attachMedia(player);
  } else {
    liveHint.textContent = "Ta przeglądarka nie obsługuje HLS.";
  }
}

form.addEventListener("submit", saveSettings);

loadSettings()
  .then(refreshStatus)
  .then(refreshArchive)
  .then(loadLivePlayer);

setInterval(refreshStatus, 5000);
setInterval(refreshArchive, 8000);
setInterval(loadLivePlayer, 10000);

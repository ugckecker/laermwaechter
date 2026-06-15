const BIEL = [47.1368, 7.2468];
const ZOOM = 14;

const DB_COLOR = (db) => {
  if (!db) return "#aaaaaa";
  if (db >= 85) return "#e94560";
  if (db >= 70) return "#ff8c00";
  if (db >= 55) return "#ffd700";
  return "#44cc88";
};

const CLASS_ICONS = {
  auto: "🚗",
  poser_engine_rev: "🏎️",
  bus: "🚌",
  garbage_truck: "🚛",
  street_cleaner: "🧹",
  humans: "👥",
  music_event: "🎵",
  construction: "🏗️",
  birds: "🐦",
  unknown: "❓",
};

export function initMap() {
  const map = L.map("map").setView(BIEL, ZOOM);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "© OpenStreetMap",
    maxZoom: 19,
  }).addTo(map);
  return map;
}

let markerGroup = null;

export function renderEvents(map, events) {
  if (markerGroup) markerGroup.clearLayers();
  markerGroup = L.layerGroup().addTo(map);

  for (const ev of events) {
    const color = DB_COLOR(ev.db_max);
    const icon = CLASS_ICONS[ev.predicted_class] ?? "❓";
    const marker = L.circleMarker([ev.lat, ev.lon], {
      radius: 10,
      fillColor: color,
      color: "#fff",
      weight: 1.5,
      opacity: 1,
      fillOpacity: 0.85,
    });

    const start = new Date(ev.start_time).toLocaleString("de-CH");
    const label = ev.human_label ? `<br><strong>Label:</strong> ${ev.human_label}` : "";

    marker.bindPopup(`
      <div class="popup-content">
        <strong>${icon} ${ev.predicted_class}</strong><br>
        dB max: ${ev.db_max ?? "—"} | dB avg: ${ev.db_avg ?? "—"}<br>
        Dauer: ${ev.duration_ms ? (ev.duration_ms / 1000).toFixed(1) + "s" : "—"}<br>
        Confidence: ${ev.confidence != null ? (ev.confidence * 100).toFixed(0) + "%" : "—"}<br>
        Node: ${ev.node_id}<br>
        Zeit: ${start}
        ${label}
      </div>
    `);

    marker.addTo(markerGroup);
  }

  return events.length;
}

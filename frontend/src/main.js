import { fetchEvents } from "./api.js";
import { initMap, renderEvents } from "./map.js";

const map = initMap();
const statusEl = document.getElementById("status");

function getFilters() {
  const classVal = document.getElementById("filter-class").value;
  const minDb = document.getElementById("filter-mindb").value;
  const period = document.getElementById("filter-period").value;

  const now = new Date();
  let fromTime;
  if (period === "1h") fromTime = new Date(now - 3600 * 1000).toISOString();
  else if (period === "24h") fromTime = new Date(now - 86400 * 1000).toISOString();
  else if (period === "7d") fromTime = new Date(now - 7 * 86400 * 1000).toISOString();

  return {
    predictedClass: classVal || undefined,
    minDb: minDb !== "" ? Number(minDb) : undefined,
    fromTime,
  };
}

async function load() {
  statusEl.textContent = "Lade…";
  try {
    const filters = getFilters();
    const events = await fetchEvents(filters);
    const count = renderEvents(map, events);
    statusEl.textContent = `${count} Event${count !== 1 ? "s" : ""} geladen`;
  } catch (err) {
    statusEl.textContent = `Fehler: ${err.message}`;
  }
}

document.getElementById("btn-load").addEventListener("click", load);

load();
setInterval(load, 30000);

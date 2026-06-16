const API_BASE = "http://192.168.1.239:5000";

export async function fetchEvents({ fromTime, toTime, nodeId, predictedClass, minDb } = {}) {
  const params = new URLSearchParams();
  if (fromTime) params.set("from_time", fromTime);
  if (toTime) params.set("to_time", toTime);
  if (nodeId) params.set("node_id", nodeId);
  if (predictedClass) params.set("predicted_class", predictedClass);
  if (minDb !== undefined && minDb !== "") params.set("min_db", minDb);

  const url = `${API_BASE}/events?${params.toString()}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`API-Fehler: ${res.status}`);
  return res.json();
}

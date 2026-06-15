# LärmWächter — ESP32 MicroPython Sensor Node
# Hardware: ESP32 + I2S Mikrofon (INMP441 oder SPH0645)
# Optional: BME280, SPS30, SCD41

import time
import math
import urequests
import network
import ujson
from machine import I2S, Pin

# ── Konfiguration ────────────────────────────────────────────────────────────
WIFI_SSID = "DEIN_NETZWERK"
WIFI_PASS = "DEIN_PASSWORT"
API_BASE  = "http://192.168.1.100:8000"  # IP des LärmWächter-Servers

NODE_ID   = "node-biel-001"
NODE_NAME = "Bahnhofstrasse Nord"
LAT       = 47.1368
LON       = 7.2468

MEASURE_INTERVAL_MS = 10_000   # Messwert alle 10s senden
DB_THRESHOLD        = 65.0     # Event-Schwelle in dB(A)
EVENT_MIN_DURATION  = 500      # ms Mindestdauer für Event
EVENT_QUIET_TIME    = 2000     # ms Ruhezeit bis Event endet

# I2S Mikrofon Pins (INMP441)
SCK_PIN = 26
WS_PIN  = 25
SD_PIN  = 33
I2S_ID  = 0

SAMPLE_RATE    = 16000
BUFFER_SAMPLES = 1024
REF_PRESSURE   = 20e-6  # 20 µPa Referenz für dB(A)

# ── WLAN ─────────────────────────────────────────────────────────────────────

def connect_wifi():
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    if not sta.isconnected():
        print(f"Verbinde mit {WIFI_SSID}...")
        sta.connect(WIFI_SSID, WIFI_PASS)
        for _ in range(20):
            if sta.isconnected():
                break
            time.sleep(0.5)
    if sta.isconnected():
        print(f"WLAN verbunden: {sta.ifconfig()[0]}")
        return True
    print("WLAN-Verbindung fehlgeschlagen")
    return False


# ── Node registrieren ─────────────────────────────────────────────────────────

def register_node():
    payload = ujson.dumps({
        "node_id": NODE_ID,
        "name": NODE_NAME,
        "lat": LAT,
        "lon": LON,
        "location_label": "Biel Bahnhof",
    })
    try:
        r = urequests.post(f"{API_BASE}/nodes/register",
                           data=payload, headers={"Content-Type": "application/json"})
        print(f"Node registriert: {r.text}")
        r.close()
    except Exception as e:
        print(f"Registrierung fehlgeschlagen: {e}")


# ── Audio lesen + RMS/dB berechnen ───────────────────────────────────────────

def init_i2s():
    return I2S(
        I2S_ID,
        sck=Pin(SCK_PIN),
        ws=Pin(WS_PIN),
        sd=Pin(SD_PIN),
        mode=I2S.RX,
        bits=32,
        format=I2S.MONO,
        rate=SAMPLE_RATE,
        ibuf=BUFFER_SAMPLES * 4,
    )


def read_rms_db(i2s_obj):
    buf = bytearray(BUFFER_SAMPLES * 4)
    i2s_obj.readinto(buf)
    samples = [int.from_bytes(buf[i:i+4], "little", True) >> 14
               for i in range(0, len(buf), 4)]
    rms_raw = math.sqrt(sum(s * s for s in samples) / len(samples))
    rms_norm = rms_raw / 32768.0
    if rms_norm < 1e-9:
        return 0.0, 0.0, rms_norm
    db_a = 20 * math.log10(rms_norm / REF_PRESSURE)
    db_peak = 20 * math.log10(max(abs(s) for s in samples) / 32768.0 / REF_PRESSURE)
    return db_a, db_peak, rms_norm


# ── Messwert senden ───────────────────────────────────────────────────────────

def send_measurement(db_a, db_peak, rms, extra=None):
    now = time.gmtime()
    ts = "{:04d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z".format(*now[:6])
    payload = {
        "node_id": NODE_ID,
        "timestamp": ts,
        "lat": LAT,
        "lon": LON,
        "db_a": round(db_a, 1),
        "db_peak": round(db_peak, 1),
        "rms": round(rms, 4),
    }
    if extra:
        payload.update(extra)
    try:
        r = urequests.post(f"{API_BASE}/measurements",
                           data=ujson.dumps(payload),
                           headers={"Content-Type": "application/json"})
        r.close()
    except Exception as e:
        print(f"Messwert-Fehler: {e}")


# ── Event senden ──────────────────────────────────────────────────────────────

def send_event(start_ms, end_ms, db_max, db_avg, predicted_class="unknown", confidence=None):
    duration_ms = end_ms - start_ms
    now = time.gmtime()
    ts_end = "{:04d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z".format(*now[:6])
    payload = {
        "node_id": NODE_ID,
        "start_time": ts_end,
        "end_time": ts_end,
        "lat": LAT,
        "lon": LON,
        "duration_ms": duration_ms,
        "db_max": round(db_max, 1),
        "db_avg": round(db_avg, 1),
        "predicted_class": predicted_class,
    }
    if confidence is not None:
        payload["confidence"] = round(confidence, 2)
    try:
        r = urequests.post(f"{API_BASE}/events",
                           data=ujson.dumps(payload),
                           headers={"Content-Type": "application/json"})
        print(f"Event gesendet: {predicted_class} {duration_ms}ms")
        r.close()
    except Exception as e:
        print(f"Event-Fehler: {e}")


# ── Haupt-Loop ────────────────────────────────────────────────────────────────

def main():
    if not connect_wifi():
        return
    register_node()
    i2s = init_i2s()

    last_measure_ms = 0
    event_active = False
    event_start_ms = 0
    event_db_list = []
    quiet_since_ms = 0

    while True:
        now_ms = time.ticks_ms()
        db_a, db_peak, rms = read_rms_db(i2s)

        # Event-Logik
        if db_a >= DB_THRESHOLD:
            if not event_active:
                event_active = True
                event_start_ms = now_ms
                event_db_list = []
                print(f"Event start: {db_a:.1f} dB")
            event_db_list.append(db_a)
            quiet_since_ms = now_ms
        elif event_active:
            quiet_elapsed = time.ticks_diff(now_ms, quiet_since_ms)
            if quiet_elapsed >= EVENT_QUIET_TIME:
                duration = time.ticks_diff(now_ms, event_start_ms)
                if duration >= EVENT_MIN_DURATION:
                    db_max = max(event_db_list)
                    db_avg = sum(event_db_list) / len(event_db_list)
                    send_event(event_start_ms, now_ms, db_max, db_avg)
                event_active = False
                event_db_list = []

        # Messwert alle 10s
        if time.ticks_diff(now_ms, last_measure_ms) >= MEASURE_INTERVAL_MS:
            send_measurement(db_a, db_peak, rms)
            last_measure_ms = now_ms

        time.sleep_ms(50)


main()

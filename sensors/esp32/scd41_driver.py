# SCD41 I2C-Treiber für MicroPython (ESP32)
# Liefert CO2 (ppm), Temperatur (°C), Luftfeuchte (%rH)
# I2C-Adresse: 0x62

import struct
import time
from machine import I2C

SCD41_ADDR           = 0x62
CMD_START_PERIODIC   = b"\x21\xb1"
CMD_READ_MEASUREMENT = b"\xec\x05"
CMD_STOP_PERIODIC    = b"\x3f\x86"


def _crc8(data: bytes) -> int:
    crc = 0xFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc << 1) ^ 0x31 if crc & 0x80 else crc << 1
        crc &= 0xFF
    return crc


class SCD41:
    def __init__(self, i2c: I2C):
        self._i2c = i2c
        self._i2c.writeto(SCD41_ADDR, CMD_STOP_PERIODIC)
        time.sleep_ms(500)
        self._i2c.writeto(SCD41_ADDR, CMD_START_PERIODIC)
        time.sleep_ms(5000)  # Erste Messung braucht ~5s

    def read(self) -> dict:
        self._i2c.writeto(SCD41_ADDR, CMD_READ_MEASUREMENT)
        time.sleep_ms(1)
        raw = self._i2c.readfrom(SCD41_ADDR, 9)

        # 3 Wörter à 2 Bytes + 1 CRC
        co2_raw  = struct.unpack(">H", raw[0:2])[0]
        temp_raw = struct.unpack(">H", raw[3:5])[0]
        hum_raw  = struct.unpack(">H", raw[6:8])[0]

        co2  = co2_raw
        temp = -45.0 + 175.0 * temp_raw / 65535.0
        hum  = 100.0 * hum_raw / 65535.0

        return {
            "co2":         co2,
            "temperature": round(temp, 1),
            "humidity":    round(hum, 1),
        }

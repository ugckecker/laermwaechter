# SPS30 UART-Treiber für MicroPython (ESP32)
# Liefert PM1.0, PM2.5, PM4.0, PM10 (µg/m³)
# Kommunikation: SHDLC über UART

import struct
import time
from machine import UART


class SPS30:
    ADDR = 0x00
    CMD_START  = 0x00
    CMD_READ   = 0x03
    CMD_STOP   = 0x01
    CMD_RESET  = 0xD3

    def __init__(self, uart: UART):
        self._uart = uart
        self.reset()
        time.sleep_ms(100)
        self._start()

    def _checksum(self, data: bytes) -> int:
        crc = 0xFF
        for b in data:
            crc ^= b
            for _ in range(8):
                crc = (crc << 1) ^ 0x31 if crc & 0x80 else crc << 1
            crc &= 0xFF
        return crc

    def _stuff(self, data: bytes) -> bytes:
        out = []
        for b in data:
            if b in (0x7E, 0x7D, 0x11, 0x13):
                out += [0x7D, b ^ 0x20]
            else:
                out.append(b)
        return bytes(out)

    def _send(self, cmd: int, data: bytes = b""):
        inner = bytes([self.ADDR, cmd, len(data)]) + data
        crc   = self._checksum(inner)
        frame = b"\x7E" + self._stuff(inner + bytes([crc])) + b"\x7E"
        self._uart.write(frame)

    def _recv(self) -> bytes:
        buf = b""
        start = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), start) < 500:
            if self._uart.any():
                buf += self._uart.read(self._uart.any())
                if len(buf) >= 7 and buf[-1] == 0x7E:
                    break
        return buf

    def reset(self):
        self._send(self.CMD_RESET)
        time.sleep_ms(50)

    def _start(self):
        # Float-Modus: 0x03, Big-Endian
        self._send(self.CMD_START, bytes([0x03, 0x00]))
        time.sleep_ms(30)

    def read(self) -> dict:
        self._send(self.CMD_READ)
        raw = self._recv()
        if len(raw) < 47:
            return {}
        # 10 Floats ab Byte 5, Big-Endian
        payload = raw[5:45]
        vals = struct.unpack(">10f", payload)
        return {
            "pm1":  round(vals[0], 1),
            "pm25": round(vals[1], 1),
            "pm4":  round(vals[2], 1),
            "pm10": round(vals[3], 1),
        }

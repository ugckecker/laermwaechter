# BME280 I2C-Treiber für MicroPython (ESP32)
# Liefert Temperatur (°C), Luftfeuchte (%rH), Luftdruck (hPa)
# I2C-Adresse: 0x76 (SDO=GND) oder 0x77 (SDO=VCC)

import struct
from machine import I2C, Pin

BME280_ADDR     = 0x76
REG_CALIB       = 0x88
REG_CTRL_HUM    = 0xF2
REG_CTRL_MEAS   = 0xF4
REG_CONFIG      = 0xF5
REG_DATA        = 0xF7
REG_CHIP_ID     = 0xD0
BME280_CHIP_ID  = 0x60


class BME280:
    def __init__(self, i2c: I2C, addr: int = BME280_ADDR):
        self._i2c = i2c
        self._addr = addr
        self._check_chip()
        self._load_calibration()
        self._configure()

    def _read(self, reg: int, n: int) -> bytes:
        return self._i2c.readfrom_mem(self._addr, reg, n)

    def _write(self, reg: int, val: int):
        self._i2c.writeto_mem(self._addr, reg, bytes([val]))

    def _check_chip(self):
        chip_id = self._read(REG_CHIP_ID, 1)[0]
        if chip_id != BME280_CHIP_ID:
            raise RuntimeError(f"BME280 nicht gefunden (chip_id=0x{chip_id:02x})")

    def _load_calibration(self):
        cal = self._read(REG_CALIB, 24)
        self._T1, self._T2, self._T3 = struct.unpack_from("<HhH", cal, 0)[0], \
            struct.unpack_from("<h", cal, 2)[0], struct.unpack_from("<h", cal, 4)[0]
        self._P = struct.unpack_from("<HhhhhhhhhH", cal, 6)

        h_cal = self._read(0xA1, 1) + self._read(0xE1, 7)
        self._H1 = h_cal[0]
        self._H2 = struct.unpack_from("<h", h_cal, 1)[0]
        self._H3 = h_cal[3]
        self._H4 = (h_cal[4] << 4) | (h_cal[5] & 0x0F)
        self._H5 = (h_cal[6] << 4) | (h_cal[5] >> 4)
        self._H6 = struct.unpack_from("<b", h_cal, 7)[0]

    def _configure(self):
        self._write(REG_CTRL_HUM, 0x01)   # Oversampling x1
        self._write(REG_CTRL_MEAS, 0x27)  # T x1, P x1, Normal mode
        self._write(REG_CONFIG, 0xA0)     # Standby 1000ms, filter off

    def read(self) -> dict:
        raw = self._read(REG_DATA, 8)
        adc_p = (raw[0] << 12) | (raw[1] << 4) | (raw[2] >> 4)
        adc_t = (raw[3] << 12) | (raw[4] << 4) | (raw[5] >> 4)
        adc_h = (raw[6] << 8) | raw[7]

        # Temperatur
        var1 = (adc_t / 16384.0 - self._T1 / 1024.0) * self._T2
        var2 = (adc_t / 131072.0 - self._T1 / 8192.0) ** 2 * self._T3
        t_fine = var1 + var2
        temp = t_fine / 5120.0

        # Luftdruck
        v1 = t_fine / 2.0 - 64000.0
        v2 = v1 * v1 * self._P[5] / 32768.0 + v1 * self._P[4] * 2.0
        v2 = v2 / 4.0 + self._P[3] * 65536.0
        v1 = (self._P[2] * v1 * v1 / 524288.0 + self._P[1] * v1) / 524288.0
        v1 = (1.0 + v1 / 32768.0) * self._P[0]
        pressure = 0.0 if v1 == 0 else \
            ((1048576.0 - adc_p) - v2 / 4096.0) * 6250.0 / v1
        pressure = pressure + (self._P[8] * pressure * pressure / 2147483648.0
                               + pressure * self._P[7] / 32768.0
                               + self._P[6]) / 16.0

        # Luftfeuchte
        h = t_fine - 76800.0
        h = (adc_h - (self._H4 * 64.0 + self._H5 / 16384.0 * h)) * \
            (self._H2 / 65536.0 * (1.0 + self._H6 / 67108864.0 * h *
             (1.0 + self._H3 / 67108864.0 * h)))
        humidity = h * (1.0 - self._H1 * h / 524288.0)
        humidity = max(0.0, min(100.0, humidity))

        return {
            "temperature": round(temp, 1),
            "humidity":    round(humidity, 1),
            "pressure":    round(pressure / 100.0, 1),  # Pa → hPa
        }

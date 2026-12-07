"""Python bridge for the native C sensor parser (CFFI), with an equivalent pure-Python fallback.

The native library is optional at runtime; the fallback keeps the application working.
"""
import os
import struct

ERROR_NAMES = {0: "ok", 1: "truncated", 2: "invalid", 3: "capacity", 4: "range"}
RECORD = struct.Struct("<IqBdB")

_ffi = None
_lib = None
if os.environ.get("CITYPULSE_SENSOR_LIB"):
    try:
        from cffi import FFI

        _ffi = FFI()
        _ffi.cdef("typedef struct { uint32_t sensor_id; int64_t timestamp_ms; uint8_t parameter; double value; uint8_t valid; uint8_t error; } cp_record_t; int cp_sensor_parse(const uint8_t *buf, size_t len, int format, cp_record_t *out, size_t out_cap, size_t *out_count, int *errors, size_t err_cap, size_t *err_count);")
        _lib = _ffi.dlopen(os.environ["CITYPULSE_SENSOR_LIB"])
    except Exception:
        _ffi = None
        _lib = None

NATIVE_SENSOR_AVAILABLE = _lib is not None


def _validate(sensor_id, timestamp_ms, value):
    if sensor_id == 0 or timestamp_ms <= 0:
        return False, 2
    if value != value or abs(value) == float("inf") or abs(value) > 1e9:
        return False, 4
    return True, 0


def _parse_binary(data):
    if len(data) < 4 or data[:4] != b"CPS1":
        return [], [2]
    records, errors, pos = [], [], 4
    while pos < len(data):
        if len(data) - pos < RECORD.size:
            return records, errors + [1]
        sensor_id, timestamp_ms, parameter, value, flags = RECORD.unpack_from(data, pos)
        pos += RECORD.size
        valid = bool(flags & 1)
        error = 0
        if valid:
            valid, error = _validate(sensor_id, timestamp_ms, value)
        if error:
            errors.append(error)
        records.append({"sensor_id": sensor_id, "timestamp_ms": timestamp_ms, "parameter": parameter, "value": value, "valid": valid, "error": ERROR_NAMES.get(error, "invalid")})
    return records, errors


def _parse_csv(data):
    records, errors = [], []
    for index, line in enumerate(data.decode("utf-8", errors="replace").splitlines()):
        if index == 0 and line.startswith("sensor_id"):
            continue
        if not line.strip():
            continue
        parts = line.split(",")
        if len(parts) != 4:
            errors.append(2)
            continue
        try:
            sensor_id, timestamp_ms, parameter, value = int(parts[0]), int(parts[1]), int(parts[2]), float(parts[3])
        except ValueError:
            errors.append(2)
            continue
        valid, error = _validate(sensor_id, timestamp_ms, value)
        if error:
            errors.append(error)
        records.append({"sensor_id": sensor_id, "timestamp_ms": timestamp_ms, "parameter": parameter, "value": value, "valid": valid, "error": ERROR_NAMES.get(error, "invalid")})
    return records, errors


def parse_sensor(data: bytes, fmt: str = "binary"):
    """Returns (records, errors). Uses the native C parser when compiled, else the Python fallback."""
    if _lib is not None and _ffi is not None:
        buf = _ffi.from_buffer(data)
        capacity = max(1, len(data) // 22 + 1)
        out = _ffi.new("cp_record_t[]", capacity)
        errs = _ffi.new("int[]", capacity)
        out_count = _ffi.new("size_t *")
        err_count = _ffi.new("size_t *")
        status = _lib.cp_sensor_parse(buf, len(data), 0 if fmt == "binary" else 1, out, capacity, out_count, errs, capacity, err_count)
        if status == 0:
            records = [{"sensor_id": out[i].sensor_id, "timestamp_ms": out[i].timestamp_ms, "parameter": out[i].parameter, "value": out[i].value, "valid": bool(out[i].valid), "error": ERROR_NAMES.get(out[i].error, "invalid")} for i in range(out_count[0])]
            return records, [errs[i] for i in range(min(err_count[0], capacity))]
    if fmt == "csv":
        return _parse_csv(data)
    return _parse_binary(data)

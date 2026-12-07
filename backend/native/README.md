# Native components

C and C++ are supporting engines only. Python/Django remain the main backend.
Native code is introduced only where it adds real value, is fully tested, and is
benchmarked against Python before any performance claim.

## C sensor parser (`c_sensor_parser/`)
- Decodes binary (`CPS1` frames) or CSV sensor payloads.
- Bounds-checked: never reads past the supplied buffer; caller-owned output buffers.
- Integrated with Python through CFFI (`apps/analytics/sensor.py`) with a pure-Python fallback.

Build and test:
```bash
cmake -S c_sensor_parser -B build/c_sensor && cmake --build build/c_sensor && ctest --test-dir build/c_sensor --output-on-failure
```

## C++ analytics (`cpp_analytics/`)
- Batch summaries, rolling mean, linear trend and z-score anomalies for environmental series.
- Integrated through pybind11 as the `citypulse_analytics` module; `apps/analytics/native.py` falls back to Python when the module is not built.

Build and test:
```bash
cmake -S cpp_analytics -B build/cpp_analytics && cmake --build build/cpp_analytics && ctest --test-dir build/cpp_analytics --output-on-failure
```

No performance claim is made anywhere until benchmarks are run and recorded.

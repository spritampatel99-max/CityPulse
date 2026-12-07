/* CityPulse native sensor parser - stable C ABI. */
#ifndef CITYPULSE_SENSOR_H
#define CITYPULSE_SENSOR_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    CP_FORMAT_BINARY = 0,
    CP_FORMAT_CSV = 1
} cp_format_t;

typedef enum {
    CP_OK = 0,
    CP_ERR_TRUNCATED = 1,
    CP_ERR_INVALID = 2,
    CP_ERR_CAPACITY = 3,
    CP_ERR_RANGE = 4
} cp_error_t;

typedef struct {
    uint32_t sensor_id;
    int64_t timestamp_ms;
    uint8_t parameter;
    double value;
    uint8_t valid; /* 1 = usable reading, 0 = rejected reading */
    uint8_t error; /* cp_error_t for this record */
} cp_record_t;

/*
 * Parse a sensor payload into caller-owned buffers.
 * Binary frame: "CPS1" magic, then repeated records:
 *   u32 sensor_id | i64 timestamp_ms | u8 parameter | f64 value (IEEE-754) | u8 flags
 * All integers little-endian; flag bit 0 = valid.
 * CSV: header optional, rows "sensor_id,timestamp_ms,parameter,value".
 * Returns CP_OK or the first fatal error. Per-record problems go to errors/err_count.
 * Never reads past buf_len; never allocates.
 */
int cp_sensor_parse(const uint8_t *buf, size_t len, cp_format_t format,
                    cp_record_t *out, size_t out_cap, size_t *out_count,
                    cp_error_t *errors, size_t err_cap, size_t *err_count);

const char *cp_sensor_version(void);

#ifdef __cplusplus
}
#endif

#endif /* CITYPULSE_SENSOR_H */

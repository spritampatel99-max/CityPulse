#include "citypulse_sensor.h"

#include <errno.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

#define CP_FRAME_HEADER 4u
#define CP_RECORD_SIZE 22u /* 4 + 8 + 1 + 8 + 1 */

static uint32_t read_u32le(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

static int64_t read_i64le(const uint8_t *p) {
    uint64_t v = 0;
    for (int i = 7; i >= 0; --i) v = (v << 8) | (uint64_t)p[i];
    return (int64_t)v;
}

static double read_f64le(const uint8_t *p) {
    uint64_t v = 0;
    for (int i = 7; i >= 0; --i) v = (v << 8) | (uint64_t)p[i];
    double d;
    memcpy(&d, &v, sizeof(d));
    return d;
}

static int validate(cp_record_t *r) {
    if (r->sensor_id == 0) { r->valid = 0; r->error = CP_ERR_INVALID; return 0; }
    if (r->timestamp_ms <= 0) { r->valid = 0; r->error = CP_ERR_INVALID; return 0; }
    if (!isfinite(r->value) || fabs(r->value) > 1e9) { r->valid = 0; r->error = CP_ERR_RANGE; return 0; }
    return 1;
}

static void push_error(cp_error_t *errors, size_t err_cap, size_t *err_count, cp_error_t code) {
    if (errors && err_count && *err_count < err_cap) errors[*err_count] = code;
    if (err_count) (*err_count)++;
}

static int parse_binary(const uint8_t *buf, size_t len, cp_record_t *out, size_t out_cap,
                        size_t *out_count, cp_error_t *errors, size_t err_cap, size_t *err_count) {
    if (len < CP_FRAME_HEADER || memcmp(buf, "CPS1", 4) != 0) return CP_ERR_INVALID;
    size_t pos = CP_FRAME_HEADER;
    while (pos < len) {
        if (len - pos < CP_RECORD_SIZE) return CP_ERR_TRUNCATED;
        if (*out_count >= out_cap) { push_error(errors, err_cap, err_count, CP_ERR_CAPACITY); return CP_ERR_CAPACITY; }
        cp_record_t r;
        r.sensor_id = read_u32le(buf + pos);
        r.timestamp_ms = read_i64le(buf + pos + 4);
        r.parameter = buf[pos + 12];
        r.value = read_f64le(buf + pos + 13);
        uint8_t flags = buf[pos + 21];
        r.valid = (uint8_t)(flags & 0x01u);
        r.error = CP_OK;
        pos += CP_RECORD_SIZE;
        if (r.valid) {
            if (!validate(&r)) push_error(errors, err_cap, err_count, (cp_error_t)r.error);
        }
        out[(*out_count)++] = r;
    }
    return CP_OK;
}

static int parse_csv(const uint8_t *buf, size_t len, cp_record_t *out, size_t out_cap,
                     size_t *out_count, cp_error_t *errors, size_t err_cap, size_t *err_count) {
    char *copy = malloc(len + 1);
    if (!copy) return CP_ERR_INVALID;
    memcpy(copy, buf, len);
    copy[len] = '\0';
    char *save = NULL;
    char *line = strtok_r(copy, "\r\n", &save);
    int first = 1;
    while (line) {
        if (first && strncmp(line, "sensor_id", 9) == 0) { first = 0; line = strtok_r(NULL, "\r\n", &save); continue; }
        first = 0;
        char *field_save = NULL;
        char *a = strtok_r(line, ",", &field_save);
        char *b = strtok_r(NULL, ",", &field_save);
        char *c = strtok_r(NULL, ",", &field_save);
        char *d = strtok_r(NULL, ",", &field_save);
        if (!a || !b || !c || !d) { push_error(errors, err_cap, err_count, CP_ERR_INVALID); line = strtok_r(NULL, "\r\n", &save); continue; }
        if (*out_count >= out_cap) { push_error(errors, err_cap, err_count, CP_ERR_CAPACITY); free(copy); return CP_ERR_CAPACITY; }
        errno = 0;
        cp_record_t r;
        r.sensor_id = (uint32_t)strtoul(a, NULL, 10);
        r.timestamp_ms = (int64_t)strtoll(b, NULL, 10);
        r.parameter = (uint8_t)strtoul(c, NULL, 10);
        r.value = strtod(d, NULL);
        r.valid = (errno == 0) ? 1 : 0;
        r.error = r.valid ? CP_OK : CP_ERR_INVALID;
        if (r.valid) validate(&r);
        if (r.error != CP_OK) push_error(errors, err_cap, err_count, (cp_error_t)r.error);
        out[(*out_count)++] = r;
        line = strtok_r(NULL, "\r\n", &save);
    }
    free(copy);
    return CP_OK;
}

int cp_sensor_parse(const uint8_t *buf, size_t len, cp_format_t format,
                    cp_record_t *out, size_t out_cap, size_t *out_count,
                    cp_error_t *errors, size_t err_cap, size_t *err_count) {
    if (!buf || !out || !out_count || !err_count) return CP_ERR_INVALID;
    *out_count = 0;
    *err_count = 0;
    if (len == 0 || out_cap == 0) return CP_ERR_INVALID;
    if (format == CP_FORMAT_BINARY) return parse_binary(buf, len, out, out_cap, out_count, errors, err_cap, err_count);
    if (format == CP_FORMAT_CSV) return parse_csv(buf, len, out, out_cap, out_count, errors, err_cap, err_count);
    return CP_ERR_INVALID;
}

const char *cp_sensor_version(void) { return "citypulse-sensor/1.0.0"; }

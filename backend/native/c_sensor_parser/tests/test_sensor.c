#include "citypulse_sensor.h"

#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

static void put_u32(uint8_t *p, uint32_t v) { for (int i = 0; i < 4; ++i) p[i] = (uint8_t)((v >> (8 * i)) & 0xff); }
static void put_i64(uint8_t *p, int64_t v) { for (int i = 0; i < 8; ++i) p[i] = (uint8_t)((v >> (8 * i)) & 0xff); }
static void put_f64(uint8_t *p, double d) { uint64_t v; memcpy(&v, &d, 8); for (int i = 0; i < 8; ++i) p[i] = (uint8_t)((v >> (8 * i)) & 0xff); }

static size_t record(uint8_t *p, uint32_t id, int64_t ts, uint8_t param, double value, uint8_t flags) {
    put_u32(p, id); put_i64(p + 4, ts); p[12] = param; put_f64(p + 13, value); p[21] = flags;
    return 22;
}

int main(void) {
    uint8_t frame[4 + 22 * 3];
    memcpy(frame, "CPS1", 4);
    size_t n = 4;
    n += record(frame + n, 7, 1700000000000LL, 2, 12.5, 1);
    n += record(frame + n, 8, 1700000001000LL, 3, NAN, 1);
    n += record(frame + n, 9, 1700000002000LL, 4, 42.0, 0);

    cp_record_t out[4];
    cp_error_t errors[4];
    size_t count = 0, errs = 0;
    assert(cp_sensor_parse(frame, n, CP_FORMAT_BINARY, out, 4, &count, errors, 4, &errs) == CP_OK);
    assert(count == 3);
    assert(out[0].valid == 1 && fabs(out[0].value - 12.5) < 1e-9);
    assert(out[1].valid == 0 && out[1].error == CP_ERR_RANGE);
    assert(out[2].valid == 0);
    assert(errs == 1);

    /* truncated frame must fail cleanly, never read past the buffer */
    assert(cp_sensor_parse(frame, n - 1, CP_FORMAT_BINARY, out, 4, &count, errors, 4, &errs) == CP_ERR_TRUNCATED);

    /* capacity is enforced */
    assert(cp_sensor_parse(frame, n, CP_FORMAT_BINARY, out, 1, &count, errors, 4, &errs) == CP_ERR_CAPACITY);

    const char *csv = "sensor_id,timestamp_ms,parameter,value\n11,1700000000000,2,12.5\n12,1700000001000,3,20.0\nbad,row\n";
    assert(cp_sensor_parse((const uint8_t *)csv, strlen(csv), CP_FORMAT_CSV, out, 4, &count, errors, 4, &errs) == CP_OK);
    assert(count == 2 && errs == 1);

    /* empty input is rejected */
    assert(cp_sensor_parse((const uint8_t *)"", 0, CP_FORMAT_CSV, out, 4, &count, errors, 4, &errs) == CP_ERR_INVALID);

    printf("C sensor parser: all tests passed (%s)\n", cp_sensor_version());
    return 0;
}

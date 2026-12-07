#include "citypulse_analytics.hpp"

#include <cassert>
#include <cmath>
#include <cstdio>
#include <limits>
#include <vector>

int main() {
    using namespace cp::analytics;
    const double nan = std::numeric_limits<double>::quiet_NaN();
    std::vector<double> values{1.0, 2.0, 3.0, 4.0, nan, 5.0};
    const Summary s = summarize(values);
    assert(s.count == 5);
    assert(std::fabs(s.mean - 3.0) < 1e-9);
    assert(std::fabs(s.median - 3.0) < 1e-9);
    assert(s.min == 1.0 && s.max == 5.0);
    assert(!s.insufficient);

    assert(summarize(std::vector<double>{nan, nan}).insufficient);

    const auto rolling = rolling_mean(values, 2);
    assert(rolling.size() == values.size());
    assert(std::fabs(rolling[1] - 1.5) < 1e-9);

    const Trend t = trend(std::vector<double>{1, 2, 3, 4});
    assert(!t.insufficient && std::fabs(t.slope - 1.0) < 1e-9);

    const auto anomalies = detect_anomalies(std::vector<double>{1, 1, 1, 100}, 1.0);
    assert(!anomalies.empty() && anomalies.front().index == 3);

    std::printf("C++ analytics: all tests passed\n");
    return 0;
}

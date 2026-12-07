#include "citypulse_analytics.hpp"

#include <algorithm>
#include <cmath>
#include <limits>

namespace cp::analytics {

namespace {
std::vector<double> clean(std::span<const double> values) {
    std::vector<double> out;
    out.reserve(values.size());
    for (double v : values) if (std::isfinite(v)) out.push_back(v);
    return out;
}
} // namespace

Summary summarize(std::span<const double> values) noexcept {
    Summary s;
    auto data = clean(values);
    s.count = data.size();
    if (data.empty()) return s;
    std::sort(data.begin(), data.end());
    s.min = data.front();
    s.max = data.back();
    double sum = 0.0;
    for (double v : data) sum += v;
    s.mean = sum / static_cast<double>(data.size());
    const std::size_t n = data.size();
    s.median = (n % 2 == 0) ? (data[n / 2 - 1] + data[n / 2]) / 2.0 : data[n / 2];
    double variance = 0.0;
    for (double v : data) variance += (v - s.mean) * (v - s.mean);
    s.stdev = std::sqrt(variance / static_cast<double>(n));
    const std::size_t idx = static_cast<std::size_t>(std::ceil(0.9 * static_cast<double>(n))) - 1;
    s.p90 = data[std::min(idx, n - 1)];
    s.insufficient = n < 2;
    return s;
}

std::vector<double> rolling_mean(std::span<const double> values, std::size_t window) {
    std::vector<double> out(values.size(), std::numeric_limits<double>::quiet_NaN());
    if (window == 0 || values.empty()) return out;
    for (std::size_t i = 0; i < values.size(); ++i) {
        double sum = 0.0;
        std::size_t used = 0;
        const std::size_t start = (i + 1 > window) ? i + 1 - window : 0;
        for (std::size_t j = start; j <= i; ++j) {
            if (std::isfinite(values[j])) { sum += values[j]; ++used; }
        }
        if (used > 0) out[i] = sum / static_cast<double>(used);
    }
    return out;
}

Trend trend(std::span<const double> values) noexcept {
    Trend t;
    std::vector<std::pair<double, double>> pts;
    for (std::size_t i = 0; i < values.size(); ++i) if (std::isfinite(values[i])) pts.emplace_back(static_cast<double>(i), values[i]);
    if (pts.size() < 2) return t;
    double mx = 0.0, my = 0.0;
    for (auto [x, y] : pts) { mx += x; my += y; }
    mx /= static_cast<double>(pts.size());
    my /= static_cast<double>(pts.size());
    double num = 0.0, den = 0.0;
    for (auto [x, y] : pts) { num += (x - mx) * (y - my); den += (x - mx) * (x - mx); }
    if (den == 0.0) return t;
    t.slope = num / den;
    t.intercept = my - t.slope * mx;
    double ss_res = 0.0, ss_tot = 0.0;
    for (auto [x, y] : pts) { const double pred = t.slope * x + t.intercept; ss_res += (y - pred) * (y - pred); ss_tot += (y - my) * (y - my); }
    t.r2 = (ss_tot == 0.0) ? 0.0 : 1.0 - ss_res / ss_tot;
    t.insufficient = false;
    return t;
}

std::vector<Anomaly> detect_anomalies(std::span<const double> values, double threshold) {
    std::vector<Anomaly> out;
    const Summary s = summarize(values);
    if (s.insufficient || s.stdev == 0.0) return out;
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (!std::isfinite(values[i])) continue;
        const double z = std::fabs((values[i] - s.mean) / s.stdev);
        if (z >= threshold) out.push_back({i, z});
    }
    return out;
}

} // namespace cp::analytics

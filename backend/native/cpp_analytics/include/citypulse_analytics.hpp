/* CityPulse C++ analytics engine - supporting batch statistics for the Python backend. */
#ifndef CITYPULSE_ANALYTICS_HPP
#define CITYPULSE_ANALYTICS_HPP

#include <cstddef>
#include <cstdint>
#include <span>
#include <vector>

namespace cp::analytics {

struct Summary {
    std::size_t count = 0;
    double mean = 0.0;
    double median = 0.0;
    double stdev = 0.0;
    double min = 0.0;
    double max = 0.0;
    double p90 = 0.0;
    bool insufficient = true;
};

struct Trend {
    double slope = 0.0;
    double intercept = 0.0;
    double r2 = 0.0;
    bool insufficient = true;
};

struct Anomaly {
    std::size_t index = 0;
    double score = 0.0;
};

Summary summarize(std::span<const double> values) noexcept;
std::vector<double> rolling_mean(std::span<const double> values, std::size_t window);
Trend trend(std::span<const double> values) noexcept;
std::vector<Anomaly> detect_anomalies(std::span<const double> values, double threshold);

} // namespace cp::analytics

#endif

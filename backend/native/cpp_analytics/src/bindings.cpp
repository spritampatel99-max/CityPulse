#include "citypulse_analytics.hpp"

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

namespace py = pybind11;

PYBIND11_MODULE(citypulse_analytics, m) {
    m.doc() = "CityPulse native analytics (supporting engine; Python remains the main backend)";
    m.def("summarize", [](const std::vector<double> &values) {
        const auto s = cp::analytics::summarize(values);
        py::dict d;
        d["count"] = s.count; d["mean"] = s.mean; d["median"] = s.median; d["stdev"] = s.stdev;
        d["min"] = s.min; d["max"] = s.max; d["p90"] = s.p90; d["insufficient"] = s.insufficient;
        return d;
    }, "Batch summary statistics (NaNs ignored)");
    m.def("rolling_mean", [](const std::vector<double> &values, std::size_t window) { return cp::analytics::rolling_mean(values, window); }, "Rolling mean with NaN-aware windows");
    m.def("trend", [](const std::vector<double> &values) {
        const auto t = cp::analytics::trend(values);
        py::dict d;
        d["slope"] = t.slope; d["intercept"] = t.intercept; d["r2"] = t.r2; d["insufficient"] = t.insufficient;
        return d;
    }, "Linear trend over finite samples");
    m.def("detect_anomalies", [](const std::vector<double> &values, double threshold) {
        py::list out;
        for (const auto &a : cp::analytics::detect_anomalies(values, threshold)) {
            py::dict d; d["index"] = a.index; d["score"] = a.score; out.append(d);
        }
        return out;
    }, "Z-score anomaly detection");
}

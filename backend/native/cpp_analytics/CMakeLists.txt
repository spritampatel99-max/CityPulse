cmake_minimum_required(VERSION 3.18)
project(citypulse_analytics CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(citypulse_analytics_core STATIC src/analytics.cpp)
# The static library is linked into the pybind11 shared module, so its
# objects must be position-independent (otherwise the link fails with
# "relocation ... can not be used when making a shared object").
set_target_properties(citypulse_analytics_core PROPERTIES POSITION_INDEPENDENT_CODE ON)
target_include_directories(citypulse_analytics_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)

find_package(pybind11 QUIET)
if(pybind11_FOUND)
  pybind11_add_module(citypulse_analytics src/bindings.cpp)
  target_link_libraries(citypulse_analytics PRIVATE citypulse_analytics_core)
endif()

enable_testing()
add_executable(test_analytics tests/test_analytics.cpp)
target_link_libraries(test_analytics PRIVATE citypulse_analytics_core)
add_test(NAME cpp_analytics COMMAND test_analytics)

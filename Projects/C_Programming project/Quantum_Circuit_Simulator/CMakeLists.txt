cmake_minimum_required(VERSION 3.15)
project(quantum_simulator C)

set(CMAKE_C_STANDARD 11)

# Find SDL2
find_package(SDL2 REQUIRED)
include_directories(${SDL2_INCLUDE_DIRS})

# Include our own header files
include_directories(include)

# Source files
set(SOURCES
        src/main.c
        src/simulator.c
        src/gates.c
        src/gui.c
)

# Build the main executable
add_executable(quantum_simulator ${SOURCES})
target_link_libraries(quantum_simulator ${SDL2_LIBRARIES})

# === SDL TEST BUILD (Optional) ===
add_executable(sdl_test src/sdl_test.c)
target_link_libraries(sdl_test ${SDL2_LIBRARIES})
target_include_directories(sdl_test PRIVATE ${SDL2_INCLUDE_DIRS})

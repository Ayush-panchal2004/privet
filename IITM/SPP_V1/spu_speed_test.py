import numpy as np
import time

MAX_NODES = 1024
FRAC_SCALE = 2**16

# Physics Matrix (Damped Harmonic Oscillator)
A00 = 1.0; A01 = 0.01; A10 = -0.3947; A11 = 0.995

# --- 1. INITIALIZE DATA ---
# We simulate exactly 1,024 independent pendulums sitting side-by-side
x0 = np.zeros(MAX_NODES)
x1 = np.zeros(MAX_NODES)

# We start them in a "Wave" formation from +10.0 to -10.0
for i in range(MAX_NODES):
    x0[i] = 10.0 * np.sin(2.0 * np.pi * i / MAX_NODES)
    x1[i] = 0.0

# --- 2. GENERATE HEX FILES FOR VERILOG ---
def float_to_q16_hex(val):
    int_val = int(val * FRAC_SCALE)
    if int_val < 0:
        int_val = (1 << 32) + int_val  # Two's complement for 32-bit
    # Format to exactly 8 hex characters
    return f"{int_val:08x}\n"

with open("init_x0.hex", "w") as f0, open("init_x1.hex", "w") as f1:
    for i in range(MAX_NODES):
        f0.write(float_to_q16_hex(x0[i]))
        f1.write(float_to_q16_hex(x1[i]))

print(f"Generated init_x0.hex and init_x1.hex for exactly {MAX_NODES} nodes.")

# --- 3. PYTHON BENCHMARK ---
# To get an accurate measurement on a fast modern CPU, we process 1,000 full frames
STEPS = 1000

print(f"\nRunning Python CPU Benchmark: {STEPS} frames of {MAX_NODES} nodes...")
start_time = time.time()

for step in range(STEPS):
    # Pure Python Loop (how software normally runs PDEs manually without vectorized C)
    next_x0 = np.zeros(MAX_NODES)
    next_x1 = np.zeros(MAX_NODES)
    for n in range(MAX_NODES):
        next_x0[n] = (A00 * x0[n]) + (A01 * x1[n])
        next_x1[n] = (A10 * x0[n]) + (A11 * x1[n])
    x0 = next_x0
    x1 = next_x1

end_time = time.time()
elapsed_s = end_time - start_time
print(f"Python Execution Time: {elapsed_s * 1000:.2f} milliseconds for {MAX_NODES * STEPS} calculations.")

# Estimate time for ONE frame (1024 nodes) in microseconds
us_per_frame = (elapsed_s / STEPS) * 1_000_000
print(f"CPU Time per single frame (1024 nodes): {us_per_frame:.2f} microseconds")

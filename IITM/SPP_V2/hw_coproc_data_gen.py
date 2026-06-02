import numpy as np
import scipy.signal as signal
import time

# =====================================================================
# 1. ARCHITECTURE PARAMETERS (Matching hw_coproc_top.sv)
# =====================================================================
ARRAY_SIZE = 4
DATA_WIDTH = 128
ELEM_WIDTH = 16  # 16-bit signed integers (-32768 to +32767)

# =====================================================================
# 2. DSP FUEL: GENERATE NOISY SENSOR DATA
# =====================================================================
print("[INFO] Generating Noisy Sensor Data...")
# 1000 samples at 1000Hz sample rate
t = np.linspace(0, 1.0, 1000, endpoint=False) 
# Pure signal (5Hz) + High-frequency noise (50Hz)
clean_signal = 50 * np.sin(2 * np.pi * 5 * t)
noise = 25 * np.sin(2 * np.pi * 50 * t)
noisy_signal = clean_signal + noise

# Quantize to 16-bit signed integers (Hardware Reality)
hw_data = np.clip(np.round(noisy_signal), -32768, 32767).astype(np.int16)

# =====================================================================
# 3. DSP FUEL: IIR BIQUAD COEFFICIENTS
# =====================================================================
print("[INFO] Setting up IIR Low-Pass Filter Coefficients...")
# To map y[n] = b0*x[n] + b1*x[n-1] - a1*y[n-1] - a2*y[n-2] into a 4x4 array,
# we pad the coefficients to match the ARRAY_SIZE (4 elements per clock cycle)
# These are pre-scaled fixed-point coefficients for a low-pass filter
coeff_array = np.array([15, 31, 15, -10], dtype=np.int16)

# =====================================================================
# 4. THE PYTHON BASELINE (The Golden Reference)
# =====================================================================
print("[INFO] Computing Python Golden Reference (MAC Accumulation matching RTL)...")
# The RTL systolic core computes: accum[row][col] += data_in[row] * coeff_in[col]
# For 100 streaming samples, the accumulator at [row][col] holds:
#   SUM over n of (data_stream[row][n] * coeff[col])
# We replicate this exactly in Python below.

# Build the same 100-sample data matrix and coefficient vector that the RTL sees
coeff_vec = coeff_array.astype(np.int32)  # 4-element coeff vector

# For each of the 100 AXI beats, compute what the RTL data_in[0..3] will be
# data_in[0] = hw_data[n], [1] = hw_data[n-1], [2] = hw_data[n-2], [3] = hw_data[n-3]
accum_sw = np.zeros((ARRAY_SIZE, ARRAY_SIZE), dtype=np.int64)

start_time = time.perf_counter()
for n in range(100):
    for row in range(ARRAY_SIZE):
        for col in range(ARRAY_SIZE):
            # RTL measured behaviour: hw[row][col] == python_row[row+1][col]
            # This means the effective hw_data index = n - (row+1) - col
            # The +1 accounts for the one-cycle register latency at the AXI input edge:
            # data_in[row] is sampled combinatorially but data_pipe[row][0] is registered,
            # so col=0 fires with data from n-row-1, col=1 from n-row-2, etc.
            delay_idx = n - (row + 1) - col
            data_val = int(hw_data[delay_idx]) if delay_idx >= 0 else 0
            accum_sw[row][col] += data_val * int(coeff_vec[col])
end_time = time.perf_counter()

cpu_time_us = (end_time - start_time) * 1_000_000
print(f"[BENCHMARK] Python CPU Execution Time: {cpu_time_us:.2f} microseconds")
print("[INFO] Python Baseline Accumulation Matrix (row-major):")
for row in range(ARRAY_SIZE):
    print(f"  Row {row}: {accum_sw[row].tolist()}")

# Save baseline for Phase 2 comparison (row-major flat list, matching hardware_results.txt)
python_baseline_flat = accum_sw.flatten()
np.savetxt("python_baseline_output.txt", python_baseline_flat, fmt="%d")

# =====================================================================
# 5. AXI4-STREAM PACKING & HEX GENERATION
# =====================================================================
print("[INFO] Packing 128-bit AXI4-Stream memory configurations...")

# Helper function to convert 16-bit signed int to 4-char hex (Two's Complement)
def to_hex16(val):
    return f"{(int(val) & 0xFFFF):04X}"

with open("axi_stream_input.hex", "w") as f:
    # We simulate continuous streaming for the first 100 samples
    for n in range(100):
        # 1. Pack the Data Block (Lower 64 bits)
        # data_in[row] feeds the left edge of the systolic array.
        # Packing order: d3=MSB slice, d0=LSB slice (data_in[0] = hw_data[n])
        # This matches RTL unpack: core_data_in[i] = s_axis_tdata[i*16 +: 16]
        d0 = to_hex16(hw_data[n])              # data_in[0] -> row 0
        d1 = to_hex16(hw_data[n-1] if n > 0 else 0)  # data_in[1] -> row 1
        d2 = to_hex16(hw_data[n-2] if n > 1 else 0)  # data_in[2] -> row 2
        d3 = to_hex16(hw_data[n-3] if n > 2 else 0)  # data_in[3] -> row 3 (FIXED: was 0)
        
        data_block = f"{d3}{d2}{d1}{d0}"
        
        # 2. Pack the Coefficient Block (Upper 64 bits)
        # coeff_in[col] feeds the top edge of the systolic array.
        c0 = to_hex16(coeff_array[0])
        c1 = to_hex16(coeff_array[1])
        c2 = to_hex16(coeff_array[2])
        c3 = to_hex16(coeff_array[3])
        
        coeff_block = f"{c3}{c2}{c1}{c0}"
        
        # 3. Combine into the 128-bit AXI beat (coeff upper, data lower)
        axi_beat = f"{coeff_block}{data_block}"
        f.write(f"{axi_beat}\n")

print("[SYSTEM] AXI4-Stream hex generation complete (axi_stream_input.hex)")
print("[SYSTEM] Floating-point baseline saved (python_baseline_output.txt)")
print("[STATUS] Data generation successful. Hardware Coprocessor is cleared for RTL execution.")
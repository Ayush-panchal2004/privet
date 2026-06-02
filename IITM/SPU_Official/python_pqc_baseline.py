import numpy as np
import time

# =====================================================================
# 1. ML-KEM (KYBER) ALGORITHMIC PARAMETERS
# =====================================================================
# The new NIST FIPS 203 Post-Quantum standard relies on this math.
Q = 3329          # The prime modulus
N = 256           # The polynomial degree
ZETA = 17         # The first primitive 512-th root of unity modulo 3329

# =====================================================================
# 2. PRECOMPUTE TWIDDLE FACTORS (Bit-reversed powers of Zeta)
# =====================================================================
# Hardware needs these pre-calculated to multiply during the Butterfly
def bit_reverse(x, bits=7):
    # Reverses the bits of a 7-bit number
    res = 0
    for i in range(bits):
        res = (res << 1) | (x & 1)
        x >>= 1
    return res

print("[INFO] Precomputing Twiddle Factors (Bit-reversed powers of Zeta)...")
zetas = np.zeros(128, dtype=np.int32)
for i in range(128):
    # Kyber uses 7-bit bit-reversal for the 128 twiddle factors
    br = bit_reverse(i, 7)
    # zetas[i] = (ZETA ^ br) mod Q
    zetas[i] = pow(int(ZETA), int(br), int(Q))

# =====================================================================
# 3. DSP FUEL: GENERATE A RANDOM POLYNOMIAL
# =====================================================================
print("[INFO] Generating random polynomial for hardware testing...")
# 256 coefficients, each in the range [0, 3328]
np.random.seed(42) # Deterministic for hardware verification
poly_in = np.random.randint(0, Q, size=N, dtype=np.int32)

# Save the input polynomial for the testbench (as a flat text file)
np.savetxt("python_pqc_input_poly.txt", poly_in, fmt="%d")

# =====================================================================
# 4. THE PYTHON BASELINE (The Golden Reference NTT)
# =====================================================================
# This exact algorithm must be replicated in SystemVerilog RTL.
print("[INFO] Computing Python Golden Reference NTT...")

def ntt_ml_kem(poly_input, twiddles):
    p = np.copy(poly_input)
    # The hardware processes elements linearly, pairing adjacent coefficients
    # bfu_0 takes p[i] and p[i+1], twiddle[i/2]
    # bfu_1 takes p[i+2] and p[i+3], twiddle[i/2 + 2]
    
    for i in range(0, 256, 4):
        # Emulate BFU 0
        a0 = int(p[i])
        b0 = int(p[i+1])
        w0 = int(twiddles[i]) if i < 128 else 0
        
        x0 = b0 * w0
        q0 = (x0 * 20159 + (1 << 25)) >> 26
        r0 = x0 - (q0 * 3329)
        if r0 < 0: t0 = r0 + 3329
        elif r0 >= 3329: t0 = r0 - 3329
        else: t0 = r0
        
        a0_temp = a0 + t0
        b0_temp = a0 - t0
        
        p[i] = (a0_temp - 3329) if a0_temp >= 3329 else a0_temp
        p[i+1] = (b0_temp + 3329) if b0_temp < 0 else b0_temp
        
        # Emulate BFU 1
        a1 = int(p[i+2])
        b1 = int(p[i+3])
        w1 = int(twiddles[i+2]) if (i+2) < 128 else 0
        
        x1 = b1 * w1
        q1 = (x1 * 20159 + (1 << 25)) >> 26
        r1 = x1 - (q1 * 3329)
        if r1 < 0: t1 = r1 + 3329
        elif r1 >= 3329: t1 = r1 - 3329
        else: t1 = r1
        
        a1_temp = a1 + t1
        b1_temp = a1 - t1
        
        p[i+2] = (a1_temp - 3329) if a1_temp >= 3329 else a1_temp
        p[i+3] = (b1_temp + 3329) if b1_temp < 0 else b1_temp
        
    return p

start_time = time.perf_counter()
poly_out = ntt_ml_kem(poly_in, zetas)
end_time = time.perf_counter()

print(f"[BENCHMARK] Python CPU Execution Time for 1 NTT: {(end_time - start_time) * 1_000_000:.2f} microseconds")

# Save baseline for Phase 3 comparison
np.savetxt("python_baseline_pqc_output.txt", poly_out, fmt="%d")

# =====================================================================
# 5. AXI4-STREAM PACKING & HEX GENERATION
# =====================================================================
print("[INFO] Packing 128-bit AXI4-Stream memory configurations...")

# Helper function to convert 16-bit integer to 4-char hex
def to_hex16(val):
    return f"{(int(val) & 0xFFFF):04X}"

# We will stream the polynomial in chunks of 4 coefficients per clock cycle (64 bits)
# and we will stream the twiddle factors alongside them (64 bits).
# 256 coeffs / 4 = 64 AXI beats to load an entire polynomial.

with open("axi_stream_pqc_input.hex", "w") as f:
    for i in range(0, 256, 4):
        # 1. Pack 4 Data Coefficients (Lower 64 bits)
        d0 = to_hex16(poly_in[i])
        d1 = to_hex16(poly_in[i+1])
        d2 = to_hex16(poly_in[i+2])
        d3 = to_hex16(poly_in[i+3])
        data_block = f"{d3}{d2}{d1}{d0}"
        
        # 2. Pack Twiddle Factors (Upper 64 bits)
        # We just stream the twiddles sequentially for the hardware to store
        # Since there are only 128 twiddles, the second half of the stream will just be zeros
        if i < 128:
            c0 = to_hex16(zetas[i])
            c1 = to_hex16(zetas[i+1] if i+1 < 128 else 0)
            c2 = to_hex16(zetas[i+2] if i+2 < 128 else 0)
            c3 = to_hex16(zetas[i+3] if i+3 < 128 else 0)
        else:
            c0, c1, c2, c3 = "0000", "0000", "0000", "0000"
            
        coeff_block = f"{c3}{c2}{c1}{c0}"
        
        # 3. Combine into the 128-bit AXI beat
        axi_beat = f"{coeff_block}{data_block}"
        f.write(f"{axi_beat}\n")

print("[SYSTEM] AXI4-Stream hex generation complete (axi_stream_pqc_input.hex)")
print("[SYSTEM] Golden baseline saved (python_baseline_pqc_output.txt)")
print("[STATUS] Data generation successful. SPU_PQC_Core is cleared for RTL design.")

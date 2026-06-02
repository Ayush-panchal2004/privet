import numpy as np
import matplotlib.pyplot as plt

# --- 1. Physics Parameters ---
m = 1.0       # Mass (kg) or Inductance (H)
k = 39.47     # Spring constant or 1/Capacitance (Tuned for ~1Hz oscillation)
c = 0.5       # Damping coefficient or Resistance
dt = 0.01     # Time step (Delta t)

# --- 2. Calculate the Continuous Matrix (A) ---
A00 = 1.0
A01 = dt
A10 = -(k / m) * dt
A11 = 1.0 - (c / m) * dt

# --- 3. Hardware Conversion (16-bit Fractional Fixed-Point) ---
# Your Verilog uses FRAC_BITS = 16, so we multiply by 2^16
FRAC_SCALE = 2**16

hw_A00 = int(A00 * FRAC_SCALE)
hw_A01 = int(A01 * FRAC_SCALE)
hw_A10 = int(A10 * FRAC_SCALE)
hw_A11 = int(A11 * FRAC_SCALE)

print("=== SYSTEMVERILOG HARDWARE COEFFICIENTS ===")
print(f"Assign these to your spu_core pins:")
print(f"coeff_A00: {hw_A00}")
print(f"coeff_A01: {hw_A01}")
print(f"coeff_A10: {hw_A10}")
print(f"coeff_A11: {hw_A11}\n")

# --- 4. Run the Software Baseline Simulation ---
MAX_NODES = 1024 # Matching your FSM memory window
x0 = np.zeros(MAX_NODES)
x1 = np.zeros(MAX_NODES)

# Initial conditions: Pull the spring to position 10.0 and let go
x0[0] = 10.0  
x1[0] = 0.0   

for n in range(MAX_NODES - 1):
    x0[n+1] = (A00 * x0[n]) + (A01 * x1[n])
    x1[n+1] = (A10 * x0[n]) + (A11 * x1[n])

# --- 5. Plot the Golden Reference ---
plt.figure(figsize=(10, 5))
plt.plot(x0, label='Position (x0)', color='blue', linewidth=2)
plt.plot(x1, label='Velocity (x1)', color='red', linestyle='--', linewidth=2)
plt.title('Phase 1 Software Baseline: Damped Harmonic Oscillator')
plt.xlabel('Clock Cycles (Time Steps)')
plt.ylabel('Amplitude')
plt.grid(True)
plt.legend()
plt.show()
import numpy as np

# --- Physical Constants (NIST/CODATA) ---
# Masses in MeV/c^2
m_p = 938.272088    # Proton mass
m_n = 939.565420    # Neutron mass
m_e = 0.510998950   # Electron mass

# Atomic Masses (approximate, binding energy included)
m_D = 1875.612928   # Deuteron mass
m_T = 2808.921133   # Triton mass
m_alpha = 3727.3794 # Alpha particle mass

# Fundamental Constants
hbar_c = 197.32698  # MeV*fm

# --- Derived Constants ---
# Reduced Mass for D-T system
mu_DT = (m_D * m_T) / (m_D + m_T) 
# Note: User requested approx 1124 MeV/c^2. 
# Calculated: (1875.6 * 2808.9) / (1875.6 + 2808.9) = 5268440 / 4684.5 ~= 1124.65
# We will use the calculated value unless strictly forced to 1124.

# --- Woods-Saxon Potential Parameters ---
# Calibrated to D-T literature
V0 = 51.5       # Real potential depth (MeV)
W0 = 5.0        # Imaginary potential depth (MeV) - absorption/fusion
a_ws = 0.55     # Diffuseness parameter (fm)
R0_const = 1.2  # Radius constant (fm) - typical nuclear scale
# Radius R = R0_const * (A1^(1/3) + A2^(1/3)) or similar. 
# For D-T, often a fixed R_ws is used or derived. 
# Let's define a typical interaction radius if needed, or just R_ws parameter.
# User prompt didn't specify R_ws explicitly, but implied standard WS.
# Let's assume R_ws is around 1.2 * (2^(1/3) + 3^(1/3)) ~= 1.2 * (1.26 + 1.44) = 3.24 fm
# Or simply provide a parameter for it.
R_ws = 3.5 # Approximate common value for light nuclei fusion

# --- Grid Parameters ---
R_max = 80.0    # fm
N_points = 2048
dr = R_max / N_points
dt = 2.0        # Time step (fm/c)

# --- Astrophysical Parameters ---
Z_D = 1
Z_T = 1
alpha_fine = 1.0 / 137.035999 # Fine structure constant
e_sq = 1.43996 # e^2 in MeV*fm (approx hbar_c * alpha)
# More precise: e^2 = 1.4399764 MeV fm

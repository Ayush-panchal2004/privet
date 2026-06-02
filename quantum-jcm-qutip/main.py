import numpy as np
import matplotlib.pyplot as plt
from qutip import *

# ================================
# Parameters
# ================================
w_atom = 1.0 * 2 * np.pi       # atomic transition frequency
w_field = 1.0 * 2 * np.pi      # cavity field frequency
g = 0.05 * 2 * np.pi           # coupling strength
N = 10                         # number of Fock states in field

tlist = np.linspace(0, 25, 500)  # time array

# ================================
# Operators
# ================================
a = destroy(N)         # annihilation operator for field
sm = sigmam()          # atomic lowering operator
sz = sigmaz()          # Pauli-Z operator

tensor_identity = qeye(N)

# ================================
# Hamiltonian
# ================================
H = (w_field * tensor(a.dag() * a, qeye(2)) +
     0.5 * w_atom * tensor(qeye(N), sz) +
     g * (tensor(a.dag(), sm) + tensor(a, sm.dag())))

# ================================
# Initial State: Atom Excited, Field in Vacuum
# ================================
psi0 = tensor(basis(N, 0), basis(2, 1))  # |0>_field ⊗ |e>_atom

# ================================
# Time Evolution (No Dissipation)
# ================================
result = mesolve(H, psi0, tlist, [], [tensor(qeye(N), sigmaz()), tensor(a.dag()*a, qeye(2))])

# ================================
# Plot Rabi Oscillations
# ================================
plt.figure(figsize=(10, 6))
plt.plot(tlist, result.expect[0], label="Atomic population ⟨σ_z⟩")
plt.plot(tlist, result.expect[1], label="Photon number ⟨a†a⟩")
plt.title("Jaynes-Cummings Model: Rabi Oscillations")
plt.xlabel("Time")
plt.ylabel("Expectation values")
plt.legend()
plt.grid()
plt.tight_layout()
plt.savefig("plots/jcm_rabi_oscillations.png")
plt.show()

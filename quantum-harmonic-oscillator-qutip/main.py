import numpy as np
import matplotlib.pyplot as plt
from qutip import basis, plot_wigner

# Quantum number (Fock state |n⟩)
n = 3

# Hilbert space dimension (should be > n)
dim = 20

# Create Fock state |n⟩
state = basis(dim, n)

# Plot Wigner function
f = plot_wigner(state)
plt.title(f"Wigner function for Fock state |{n}⟩")
plt.tight_layout()
plt.savefig("wigner_n3.png")
plt.show()

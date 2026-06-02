# main.py

# ============================
# 🔹 1. Import Libraries
# ============================
import numpy as np
import matplotlib.pyplot as plt

# ============================
# 🔹 2. Define Constants
# ============================
hbar = 1.055e-34         # Reduced Planck constant (J.s)
m = 9.11e-31             # Electron mass (kg)
L = 1e-9                 # Width of the well (1 nm)

# ============================
# 🔹 3. Define Functions
# ============================

# Wavefunction ψₙ(x)
def psi_n(x, n, L=L):
    return np.sqrt(2 / L) * np.sin(n * np.pi * x / L)

# Energy eigenvalue Eₙ
def energy_n(n, hbar=hbar, m=m, L=L):
    return (n**2 * np.pi**2 * hbar**2) / (2 * m * L**2)

# ============================
# 🔹 4. Plot Wavefunctions
# ============================
def plot_wavefunctions():
    x = np.linspace(0, L, 1000)
    plt.figure(figsize=(10, 6))
    for n in range(1, 4):
        plt.plot(x, psi_n(x, n), label=f'n = {n}')
    plt.title("Wavefunctions in 1D Infinite Potential Well")
    plt.xlabel("Position x (m)")
    plt.ylabel("ψ(x)")
    plt.legend()
    plt.grid(True)
    plt.savefig("plots/wavefunctions.png")
    plt.show()

# ============================
# 🔹 5. Plot Energy Levels
# ============================
def plot_energy_levels():
    plt.figure(figsize=(10, 6))
    for n in range(1, 6):
        E = energy_n(n)
        plt.hlines(E, 0, L, label=f'n = {n}')
    plt.title("Energy Levels of Quantum Particle")
    plt.ylabel("Energy (Joules)")
    plt.xlabel("Well Width")
    plt.legend()
    plt.grid(True)
    plt.savefig("plots/energy_levels.png")
    plt.show()

# ============================
# 🔹 6. Main Driver Code
# ============================
if __name__ == "__main__":
    plot_wavefunctions()
    plot_energy_levels()

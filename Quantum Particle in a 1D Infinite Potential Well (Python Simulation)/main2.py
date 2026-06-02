# main.py

# ============================
# 1. Import Libraries
# ============================
import numpy as np
import matplotlib.pyplot as plt
import os

# Create 'plots' folder if it doesn't exist
os.makedirs("plots", exist_ok=True)

# ============================
# 2. Define Constants
# ============================
hbar = 1.055e-34         # Reduced Planck constant (J.s)
m = 9.11e-31             # Electron mass (kg)
L = 1e-9                 # Width of the well (1 nm in meters)
eV = 1.602e-19           # Electronvolt in Joules for unit conversion

# ============================
# 3. Define Functions
# ============================

def psi_n(x, n, L=L):
    """
    Calculate the nth wavefunction ψₙ(x) in a 1D infinite potential well.
    """
    return np.sqrt(2 / L) * np.sin(n * np.pi * x / L)

def energy_n(n, hbar=hbar, m=m, L=L):
    """
    Calculate the energy eigenvalue Eₙ for quantum number n.
    """
    return (n**2 * np.pi**2 * hbar**2) / (2 * m * L**2)

# ============================
# 4. Plot Probability Densities |ψₙ(x)|²
# ============================
def plot_probability_densities():
    x = np.linspace(0, L, 1000)
    x_nm = x * 1e9  # convert meters to nanometers for x-axis
    
    plt.figure(figsize=(10, 6))
    for n in range(1, 4):
        psi_sq = psi_n(x, n)**2
        plt.plot(x_nm, psi_sq, label=f'n = {n}')
    
    plt.title("Probability Densities |ψₙ(x)|² in 1D Infinite Potential Well")
    plt.xlabel("Position x (nm)")
    plt.ylabel("|ψₙ(x)|²")
    plt.legend()
    plt.grid(True)
    plt.savefig("plots/probability_densities.png")
    plt.show()

# ============================
# 5. Plot Energy Levels
# ============================
def plot_energy_levels():
    plt.figure(figsize=(10, 6))
    for n in range(1, 6):
        E = energy_n(n) / eV  # Convert Joules to eV
        plt.hlines(E, 0, L * 1e9, colors='b', linestyles='-', label=f'n = {n}' if n == 1 else "")
        plt.text(L * 1e9 * 1.05, E, f'{E:.2f} eV', va='center')
    
    plt.title("Energy Levels of Quantum Particle in 1D Infinite Potential Well")
    plt.xlabel("Position x (nm)")
    plt.ylabel("Energy (eV)")
    plt.xlim(0, L * 1e9 * 1.2)
    plt.ylim(0, energy_n(6) / eV)
    plt.grid(True)
    plt.legend()
    plt.savefig("plots/energy_levels.png")
    plt.show()

# ============================
# 6. Main Driver Code
# ============================
if __name__ == "__main__":
    plot_probability_densities()
    plot_energy_levels()

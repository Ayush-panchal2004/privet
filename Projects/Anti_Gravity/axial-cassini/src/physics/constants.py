"""
Physical Constants Module
Source: CODATA 2022
"""

import scipy.constants as const

# Fundamental Constants
c = const.c                  # Speed of light in vacuum [m/s]
hbar = const.hbar            # Reduced Planck constant [J·s]
G = const.G                  # Gravitational constant [m^3 kg^-1 s^-2]
e = const.e                  # Elementary charge [C]
kB = const.k                 # Boltzmann constant [J/K]
epsilon_0 = const.epsilon_0  # Vacuum permittivity [F/m]
mu_0 = const.mu_0            # Vacuum permeability [N/A^2]
pi = const.pi                # Pi
k_e = 1 / (4 * const.pi * epsilon_0) # Coulomb constant [N·m^2/C^2]

# Particle Masses [kg]
m_e = const.m_e              # Electron mass
m_p = const.m_p              # Proton mass
m_n = const.m_n              # Neutron mass
m_alpha = 6.6446573357e-27   # Alpha particle mass (approx)

# Atomic & Nuclear Properties
R_e = const.physical_constants['classical electron radius'][0] # [m]
a_0 = const.physical_constants['Bohr radius'][0]               # [m]
alpha = const.fine_structure                                   # Fine-structure constant

# Conversion Factors
eV = const.eV                # Electron-volt to Joules
MeV = 1e6 * eV               # Mega-electron-volt to Joules
fm = 1e-15                   # Femtometer (Fermi) to meters
barn = 1e-28                 # Barn to m^2

# Carbon-12 Specifics
Z_C12 = 6
A_C12 = 12
# Nuclear radius approximation R = r0 * A^(1/3)
r0 = 1.25 * fm
R_C12 = r0 * (A_C12**(1/3))

import numpy as np
import matplotlib.pyplot as plt
import h5py
from src.physics.constants import pi

def plot_bragg_curve(depths, energy_losses, filename="bragg_curve.png"):
    """
    Plots the Bragg Curve (Energy Loss vs Depth).
    depths: Array of depth values [m]
    energy_losses: Array of dE/dx values [J/m] or deposited energy per bin
    """
    plt.figure(figsize=(10, 6))
    plt.plot(depths * 1e6, energy_losses, 'b-', label='Simulation') # Depth in microns
    plt.xlabel('Depth (microns)')
    plt.ylabel('Energy Loss (dE/dx)')
    plt.title('Bragg Curve')
    plt.grid(True)
    plt.legend()
    plt.savefig(filename)
    plt.close()

def plot_rutherford_dist(scattering_angles, filename="rutherford_dist.png"):
    """
    Plots the histogram of scattering angles vs theoretical Rutherford distribution.
    scattering_angles: Array of angles in radians.
    """
    plt.figure(figsize=(10, 6))
    
    # Histogram of simulated data
    # We plot dN/dOmega vs theta
    # dOmega = 2 pi sin(theta) dtheta
    # So we bin in theta, then divide count by sin(theta)
    
    bins = np.linspace(0.1, pi, 50) # Avoid 0 singularity
    counts, bin_edges = np.histogram(scattering_angles, bins=bins)
    centers = 0.5 * (bin_edges[1:] + bin_edges[:-1])
    
    # Normalize
    solid_angle_factor = 2 * pi * np.sin(centers) * (bin_edges[1] - bin_edges[0])
    differential_cross_section = counts / solid_angle_factor
    
    plt.semilogy(centers * 180/pi, differential_cross_section, 'o', label='Simulation')
    
    # Theoretical Rutherford: sigma ~ 1/sin^4(theta/2)
    # Normalize to match at a specific point (e.g. 90 degrees) or just shape
    ref_idx = len(centers) // 2
    if differential_cross_section[ref_idx] > 0:
        scale = differential_cross_section[ref_idx] * (np.sin(centers[ref_idx]/2)**4)
        theory = scale / (np.sin(centers/2)**4)
        plt.semilogy(centers * 180/pi, theory, 'r--', label='Rutherford Theory')
    
    plt.xlabel('Scattering Angle (degrees)')
    plt.ylabel('Differential Cross Section (arb. units)')
    plt.title('Rutherford Scattering Distribution')
    plt.legend()
    plt.grid(True, which="both", ls="-")
    plt.savefig(filename)
    plt.close()

def plot_phase_space(x, px, filename="phase_space.png"):
    """
    Plots a Poincaré phase space section (x vs px).
    """
    plt.figure(figsize=(8, 8))
    plt.plot(x, px, 'k.', markersize=0.5, alpha=0.5)
    plt.xlabel('Position x [m]')
    plt.ylabel('Momentum px [kg m/s]')
    plt.title('Poincaré Phase Space Section')
    plt.grid(True)
    plt.savefig(filename)
    plt.close()

def export_data(filename, events_data):
    """
    Exports event data to HDF5.
    events_data: List of tuples (theta, dE, type)
    """
    # Convert to numpy array
    data_arr = np.array(events_data, dtype=[
        ('theta', 'f8'),
        ('dE', 'f8'),
        ('type', 'i4')
    ])
    
    with h5py.File(filename, 'w') as f:
        dset = f.create_dataset("events", data=data_arr)
        dset.attrs['description'] = "Scattering Event Data"
        dset.attrs['columns'] = "theta (rad), dE (J), interaction_type"

import numpy as np
import matplotlib.pyplot as plt

# --- 1. CONFIGURATION ---
N = 100   # Small grid for fast calculation (30x30 = 900 pixels)
L = 1.0

print(f"Calculating Eigenmodes for a {N}x{N} Lattice...")
print("Constructing Hamiltonian Matrix... (This uses RAM!)")

# --- 2. BUILD THE MATRIX (The Hamiltonian) ---
# We flatten the 2D grid into a 1D list of size N*N
# Then we build the connection map (Laplacian)
size = N * N
H = np.zeros((size, size))

for i in range(size):
    # Map 1D index 'i' back to 2D coordinates (x, y)
    x = i % N
    y = i // N
    
    # Self connection (The "Center" term)
    H[i, i] = 4.0 
    
    # Neighbor connections (Up, Down, Left, Right)
    # We check boundaries to avoid wrapping around
    if x > 0:   H[i, i-1] = -1.0 # Left
    if x < N-1: H[i, i+1] = -1.0 # Right
    if y > 0:   H[i, i-N] = -1.0 # Down
    if y < N-1: H[i, i+N] = -1.0 # Up

# --- 3. THE MAGIC (Eigenvalue Decomposition) ---
# This finds the "Fundamental Frequencies" (eigenvalues)
# and "Fundamental Shapes" (eigenvectors)
eigenvalues, eigenvectors = np.linalg.eigh(H)

# --- 4. VISUALIZE THE "YANTRAS" ---
# Let's plot the first 9 lowest energy modes
fig, axes = plt.subplots(3, 3, figsize=(10, 10))
fig.suptitle(f"The Fundamental Modes (Yantras) of a {N}x{N} Universe", fontsize=16, color='white')
fig.patch.set_facecolor('#121212')

for k in range(9):
    ax = axes.flat[k]
    
    # Extract the k-th mode and reshape it back to 2D
    mode_shape = eigenvectors[:, k].reshape(N, N)
    
    # Plot
    im = ax.imshow(mode_shape, cmap='seismic', origin='lower')
    ax.set_title(f"Mode #{k}: Energy={eigenvalues[k]:.2f}", color='white', fontsize=10)
    ax.axis('off')

plt.tight_layout()
plt.show()
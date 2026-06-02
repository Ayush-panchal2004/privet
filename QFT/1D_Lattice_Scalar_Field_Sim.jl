using LinearAlgebra
using Plots
# If you don't have Plots yet, run: import Pkg; Pkg.add("Plots")

# --- 1. CONFIGURATION ---
N = 40    # Let's start with 40x40 (1600 pixels) to test speed
L = 1.0

println("Calculating Eigenmodes for a $N x $N Lattice...")

# --- 2. BUILD THE MATRIX (The Hamiltonian) ---
size_grid = N * N
H = zeros(size_grid, size_grid)

# Helper function to turn (x,y) coordinates into a single index 1..Size
# In Julia, arrays start at 1, not 0!
function get_index(x, y)
    return (y - 1) * N + x
end

println("Constructing Hamiltonian Matrix...")

# Loop through every pixel (x, y)
for y in 1:N
    for x in 1:N
        # Current pixel index
        i = get_index(x, y)

        # Self connection (The "Center" term)
        H[i, i] = 4.0

        # Neighbor connections (Up, Down, Left, Right)
        # We check boundaries (1 to N)
        if x > 1
            H[i, get_index(x - 1, y)] = -1.0
        end # Left
        if x < N
            H[i, get_index(x + 1, y)] = -1.0
        end # Right
        if y > 1
            H[i, get_index(x, y - 1)] = -1.0
        end # Down
        if y < N
            H[i, get_index(x, y + 1)] = -1.0
        end # Up
    end
end

# --- 3. THE MAGIC (Eigenvalue Decomposition) ---
println("Solving Schrödinger Equation (Diagonalizing)...")
solution = eigen(H)
vals = solution.values
vecs = solution.vectors

# --- 4. VISUALIZE THE "YANTRAS" ---
println("Plotting...")

# We prepare a list of 9 plots
plot_list = []

for k in 1:9
    # Extract the k-th eigenvector (column k)
    mode_vector = vecs[:, k]

    # Reshape it back into a 2D grid (NxN)
    # Julia reshapes column-major, so this matches our loop
    mode_grid = reshape(mode_vector, N, N)

    # Create the heatmap
    p = heatmap(mode_grid,
        title="Mode #$k",
        c=:seismic,
        legend=false,
        axis=false,
        aspect_ratio=:equal)
    push!(plot_list, p)
end

# Combine all 9 plots into a 3x3 grid
final_plot = plot(plot_list..., layout=(3, 3), size=(800, 800))

# Display it
display(final_plot)
println("Done! Look at the 'Julia Plots' panel.")
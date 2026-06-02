import pandas as pd
import matplotlib.pyplot as plt
from shapely.geometry import Polygon
from shapely import affinity
import os

# --- Geometry Setup ---
TREE_COORDS = [
    (0.0, 0.8), (0.125, 0.5), (0.0625, 0.5), (0.2, 0.25), (0.1, 0.25),
    (0.35, 0.0), (0.075, 0.0), (0.075, -0.2), (-0.075, -0.2), (-0.075, 0.0),
    (-0.35, 0.0), (-0.1, 0.25), (-0.2, 0.25), (-0.0625, 0.5), (-0.125, 0.5)
]

def get_tree_poly(x, y, deg):
    poly = Polygon(TREE_COORDS)
    poly = affinity.rotate(poly, deg, origin=(0, 0))
    poly = affinity.translate(poly, xoff=x, yoff=y)
    return poly

def clean_val(v):
    if isinstance(v, str) and v.startswith('s'):
        return float(v[1:])
    return float(v)

def calculate_score(subset, n):
    if len(subset) == 0: return float('inf'), 0
    min_x, min_y, max_x, max_y = float('inf'), float('inf'), float('-inf'), float('-inf')
    polys = []
    for _, r in subset.iterrows():
        p = get_tree_poly(r['x'], r['y'], r['deg'])
        polys.append(p)
        minx, miny, maxx, maxy = p.bounds
        min_x = min(min_x, minx)
        min_y = min(min_y, miny)
        max_x = max(max_x, maxx)
        max_y = max(max_y, maxy)
    
    s = max(max_x - min_x, max_y - min_y)
    score = (s ** 2) / n
    return score, polys, min_x, max_x, min_y, max_y

def main():
    fname = 'Santa_2025.csv'
    output_dir = 'Santa_2025'
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    print(f"Loading {fname}...")
    df = pd.read_csv(fname)
    
    for col in ['x', 'y', 'deg']:
        df[col] = df[col].apply(clean_val)
        
    df['N'] = df['id'].apply(lambda x: int(str(x).split('_')[0]))
    
    print("Generating images...")
    
    unique_ns = sorted(df['N'].unique())
    total_ns = len(unique_ns)
    
    for i, n in enumerate(unique_ns):
        subset = df[df['N'] == n]
        score, polys, min_x, max_x, min_y, max_y = calculate_score(subset, n)
        
        # Create plot
        fig, ax = plt.subplots(figsize=(6, 6))
        
        # Plot trees
        for p in polys:
            x, y = p.exterior.xy
            ax.fill(x, y, color='forestgreen', alpha=0.7)
            ax.plot(x, y, color='darkgreen', linewidth=0.5)
            
        # Draw bounding box (approximate square based on reduced metric)
        # Note: The visual bounding box might be slightly different depending on how 's' is interpreted visually vs mathematically
        # But we will just plot the trees and let the axis adjust
        
        ax.set_aspect('equal')
        # Add some margin
        margin = max(max_x - min_x, max_y - min_y) * 0.1
        ax.set_xlim(min_x - margin, max_x + margin)
        ax.set_ylim(min_y - margin, max_y + margin)
        
        ax.set_title(f"N = {n} | Score = {score:.6f}", fontsize=12, fontweight='bold')
        plt.tight_layout()
        
        save_path = os.path.join(output_dir, f"N_{n}.png")
        plt.savefig(save_path, dpi=100)
        plt.close(fig)
        
        if (i + 1) % 10 == 0:
            print(f"  Processed {i + 1}/{total_ns} (N={n})")
            
    print("Done! Check logic in 'Santa_2025' folder.")

if __name__ == "__main__":
    main()

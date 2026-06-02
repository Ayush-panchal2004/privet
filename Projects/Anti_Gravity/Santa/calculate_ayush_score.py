import pandas as pd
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
    if len(subset) == 0: return float('inf')
    min_x, min_y, max_x, max_y = float('inf'), float('inf'), float('-inf'), float('-inf')
    for _, r in subset.iterrows():
        p = get_tree_poly(r['x'], r['y'], r['deg'])
        minx, miny, maxx, maxy = p.bounds
        min_x = min(min_x, minx)
        min_y = min(min_y, miny)
        max_x = max(max_x, maxx)
        max_y = max(max_y, maxy)
    
    # Side of the square bounding box
    s = max(max_x - min_x, max_y - min_y)
    
    # Official Metric: s^2 / n
    return (s ** 2) / n

def main():
    fname = '70.31.csv'
    if not os.path.exists(fname):
        print(f"Error: {fname} not found.")
        return

    print(f"Loading {fname}...")
    df = pd.read_csv(fname)
    
    for col in ['x', 'y', 'deg']:
        df[col] = df[col].apply(clean_val)
    
    # Extract N from id (e.g., '001_0' -> 1)
    df['N'] = df['id'].apply(lambda x: int(str(x).split('_')[0]))
    
    total_score = 0
    scores = {}
    
    print("Calculating scores per N (using s^2 / n)...")
    for n in sorted(df['N'].unique()):
        subset = df[df['N'] == n]
        score = calculate_score(subset, n)
        scores[n] = score
        total_score += score
        # print(f"N={n}: {score}")
        
    print("-" * 30)
    print(f"Total Score: {total_score}")
    
    if total_score < 69:
        print("Verdict: The score is LOWER than 69.")
    else:
        print("Verdict: The score is NOT lower than 69.")

if __name__ == "__main__":
    main()

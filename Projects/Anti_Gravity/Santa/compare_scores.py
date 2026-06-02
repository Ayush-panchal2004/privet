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

def load_and_score(fname):
    if not os.path.exists(fname):
        print(f"Error: {fname} not found.")
        return {}
    
    print(f"Loading {fname}...")
    try:
        df = pd.read_csv(fname)
        
        # Check if columns allow 's' stripping
        for col in ['x', 'y', 'deg']:
            df[col] = df[col].apply(clean_val)
        
        # Extract N from id if needed, or assume it's correct
        # Some files might miss 'id' column if they are not submission files, but user files seem to be submission files
        if 'id' in df.columns:
            df['N'] = df['id'].apply(lambda x: int(str(x).split('_')[0]))
        
        scores = {}
        for n in sorted(df['N'].unique()):
            subset = df[df['N'] == n]
            scores[n] = calculate_score(subset, n)
            
        return scores
    except Exception as e:
        print(f"Error processing {fname}: {e}")
        return {}

def main():
    file1 = '70.31.csv'
    file2 = 'Ayush_Santa.csv'
    
    scores1 = load_and_score(file1)
    scores2 = load_and_score(file2)
    
    print("\nComparison (Ayush_Santa - 70.31):")
    print(f"{'N':<5} | {'70.31 Score':<15} | {'Ayush Score':<15} | {'Difference (Ayush - 70.31)':<25} | {'Better File':<15}")
    print("-" * 85)
    
    total_diff = 0
    better_count_1 = 0
    better_count_2 = 0
    
    all_ns = sorted(set(scores1.keys()) | set(scores2.keys()))
    
    for n in all_ns:
        s1 = scores1.get(n, float('inf'))
        s2 = scores2.get(n, float('inf'))
        
        diff = s2 - s1
        if s1 == float('inf') or s2 == float('inf'):
             diff_str = "N/A"
        else:
             total_diff += diff
             diff_str = f"{diff:+.6f}"
        
        better = "SAME"
        if s1 < s2:
            better = file1
            better_count_1 += 1
        elif s2 < s1:
            better = file2
            better_count_2 += 1
            
        print(f"{n:<5} | {s1:<15.6f} | {s2:<15.6f} | {diff_str:<25} | {better:<15}")

    print("-" * 85)
    print(f"Total Score 70.31.csv: {sum(s for s in scores1.values() if s != float('inf')):.6f}")
    print(f"Total Score Ayush_Santa.csv: {sum(s for s in scores2.values() if s != float('inf')):.6f}")
    print(f"Total Difference: {total_diff:.6f}")
    print(f"Ayush is better in {better_count_2} Ns")
    print(f"70.31 is better in {better_count_1} Ns")

if __name__ == "__main__":
    main()

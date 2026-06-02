import pandas as pd
from shapely.geometry import Polygon
from shapely import affinity
import os
import traceback

# --- Configuration ---
SOURCE_FILES = [
    '70.378875862989_20260126_045659.csv',
    'submission (11).csv'
]

OUTPUT_FILE = 'great(1).csv'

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

def calculate_score(subset):
    if len(subset) == 0: return float('inf')
    min_x, min_y, max_x, max_y = float('inf'), float('inf'), float('-inf'), float('-inf')
    for _, r in subset.iterrows():
        p = get_tree_poly(r['x'], r['y'], r['deg'])
        minx, miny, maxx, maxy = p.bounds
        min_x = min(min_x, minx)
        min_y = min(min_y, miny)
        max_x = max(max_x, maxx)
        max_y = max(max_y, maxy)
    return max(max_x - min_x, max_y - min_y)

def main():
    try:
        print("SCRIPT STARTED", flush=True)
        print("Loading valid source files...", flush=True)
        
        dfs = {}
        for fname in SOURCE_FILES:
            if os.path.exists(fname):
                print(f"  Loading {fname}...", flush=True)
                try:
                    df = pd.read_csv(fname)
                    if not all(c in df.columns for c in ['id', 'x', 'y', 'deg']):
                        print(f"    Skipping {fname}: Missing columns.", flush=True)
                        continue
                    
                    for col in ['x', 'y', 'deg']:
                        df[col] = df[col].apply(clean_val)
                    df['N'] = df['id'].apply(lambda x: int(str(x).split('_')[0]))
                    
                    dfs[fname] = df
                except Exception as e:
                    print(f"    Error reading {fname}: {e}", flush=True)
            else:
                print(f"  Warning: {fname} does not exist. Skipping.", flush=True)
                
        if not dfs:
            print("No valid source files found!", flush=True)
            return

        print("\nCalculating scores and merging...", flush=True)
        
        best_rows = []
        total_score = 0
        source_contribution = {fname: 0 for fname in dfs.keys()}
        
        for n in range(1, 201):
            best_n_score = float('inf')
            best_n_subset = None
            best_source = None
            
            for fname, df in dfs.items():
                subset = df[df['N'] == n]
                if len(subset) == 0: continue
                
                score = calculate_score(subset)
                
                if score < best_n_score - 1e-9:
                    best_n_score = score
                    best_n_subset = subset
                    best_source = fname
                elif score <= best_n_score and best_n_subset is None:
                    best_n_score = score
                    best_n_subset = subset
                    best_source = fname
                    
            if best_n_subset is not None:
                best_rows.append(best_n_subset)
                total_score += best_n_score
                source_contribution[best_source] += 1
            else:
                print(f"Warning: No valid configuration found for N={n}", flush=True)
                
        print("\nWriting output...", flush=True)
        final_df = pd.concat(best_rows)
        
        final_df['N_int'] = final_df['N']
        final_df['sub_id'] = final_df['id'].apply(lambda x: int(str(x).split('_')[1]))
        final_df = final_df.sort_values(['N_int', 'sub_id'])
        
        # Add 's' prefix
        final_cols = ['id', 'x', 'y', 'deg']
        for col in ['x', 'y', 'deg']:
            final_df[col] = final_df[col].apply(lambda x: f"s{x}")
        
        final_df[final_cols].to_csv(OUTPUT_FILE, index=False)
        
        print("-" * 40, flush=True)
        print(f"Successfully created {OUTPUT_FILE}", flush=True)
        print(f"Total Combined Score: {total_score:.6f}", flush=True)
        print("\nContributions by file:", flush=True)
        for fname, count in source_contribution.items():
            print(f"  {fname}: {count} Ns", flush=True)
            
    except Exception:
        print("CRITICAL ERROR IN SCRIPT:", flush=True)
        traceback.print_exc()

if __name__ == "__main__":
    main()

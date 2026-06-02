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
    
    s = max(max_x - min_x, max_y - min_y)
    return (s ** 2) / n

def load_df(fname):
    print(f"Loading {fname}...")
    df = pd.read_csv(fname)
    for col in ['x', 'y', 'deg']:
        df[col] = df[col].apply(clean_val)
    if 'id' in df.columns:
        df['N'] = df['id'].apply(lambda x: int(str(x).split('_')[0]))
    return df

def main():
    file1 = '70.31.csv'
    file2 = 'Ayush_Santa.csv'
    output_file = 'Santa_2025.csv'
    
    if not os.path.exists(file1) or not os.path.exists(file2):
        print("Error: Input files not found.")
        return

    df1 = load_df(file1)
    df2 = load_df(file2)
    
    best_rows = []
    total_score = 0
    count_f1 = 0
    count_f2 = 0
    
    print("\nMerging best configurations...")
    
    for n in range(1, 201):
        sub1 = df1[df1['N'] == n]
        sub2 = df2[df2['N'] == n]
        
        score1 = calculate_score(sub1, n)
        score2 = calculate_score(sub2, n)
        
        if score1 < score2:
            best_rows.append(sub1)
            total_score += score1
            count_f1 += 1
            # print(f"N={n}: Takes 70.31 (Score: {score1:.6f} vs {score2:.6f})")
        else:
            best_rows.append(sub2)
            total_score += score2
            count_f2 += 1
            # if score2 < score1:
            #     print(f"N={n}: Takes Ayush (Score: {score2:.6f} vs {score1:.6f})")
            
    print("-" * 30)
    print(f"Total Combined Score: {total_score:.6f}")
    print(f"Taken from {file1}: {count_f1}")
    print(f"Taken from {file2}: {count_f2}")
    
    # Concatenate and Format
    final_df = pd.concat(best_rows)
    final_df['N_int'] = final_df['N']
    # Extract sub_id for sorting: id is like '001_0', '002_1'
    final_df['sub_id'] = final_df['id'].apply(lambda x: int(str(x).split('_')[1]))
    
    final_df = final_df.sort_values(['N_int', 'sub_id'])
    
    # Add 's' prefix
    final_cols = ['id', 'x', 'y', 'deg']
    for col in ['x', 'y', 'deg']:
        final_df[col] = final_df[col].apply(lambda x: f"s{x}")
        
    final_df[final_cols].to_csv(output_file, index=False)
    print(f"Successfully created {output_file}")

if __name__ == "__main__":
    main()

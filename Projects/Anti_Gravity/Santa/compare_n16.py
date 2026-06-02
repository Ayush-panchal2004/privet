import pandas as pd
from shapely.geometry import Polygon
from shapely import affinity

file_new = 'submission (11).csv'
file_old = '70.378875862989_20260126_045659.csv'

def clean_val(v):
    if isinstance(v, str) and v.startswith('s'):
        return float(v[1:])
    return float(v)

print("Loading files...")
df_new = pd.read_csv(file_new)
df_old = pd.read_csv(file_old)

# Filter N=16
n16_new = df_new[df_new['id'].str.startswith('016_')].copy()
n16_old = df_old[df_old['id'].str.startswith('016_')].copy()

print(f"N=16 New rows: {len(n16_new)}")
print(f"N=16 Old rows: {len(n16_old)}")

print("\n--- Comparing Values (Head) ---")
cols = ['x', 'y', 'deg']
for i in range(len(n16_new)):
    row_new = n16_new.iloc[i]
    row_old = n16_old.iloc[i]
    
    print(f"Row {i}:")
    diffs = []
    for c in cols:
        v_new = clean_val(row_new[c])
        v_old = clean_val(row_old[c])
        if abs(v_new - v_old) > 1e-9:
            diffs.append(f"{c}: {v_new} vs {v_old}")
            
    if diffs:
        print("  DIFFERENCE FOUND: " + ", ".join(diffs))
    else:
        print("  Identical")

# Check overlaps with strict tolerance
TREE_COORDS = [
    (0.0, 0.8), (0.125, 0.5), (0.0625, 0.5), (0.2, 0.25), (0.1, 0.25),
    (0.35, 0.0), (0.075, 0.0), (0.075, -0.2), (-0.075, -0.2), (-0.075, 0.0),
    (-0.35, 0.0), (-0.1, 0.25), (-0.2, 0.25), (-0.0625, 0.5), (-0.125, 0.5)
]

def check_overlaps(df_subset, name):
    print(f"\nChecking strict overlaps for {name}...")
    polys = []
    ids = df_subset['id'].values
    for _, r in df_subset.iterrows():
        x = clean_val(r['x'])
        y = clean_val(r['y'])
        deg = clean_val(r['deg'])
        
        p = Polygon(TREE_COORDS)
        p = affinity.rotate(p, deg, origin=(0, 0))
        p = affinity.translate(p, xoff=x, yoff=y)
        polys.append(p)
        
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            if polys[i].intersects(polys[j]):
                # STRICT checks
                area = polys[i].intersection(polys[j]).area
                if area > 1e-12: # Extremely strict
                    print(f"  Overlap {ids[i]} vs {ids[j]} Area: {area:.20f}")
                    return True
    return False

check_overlaps(n16_new, "NEW")
check_overlaps(n16_old, "OLD")

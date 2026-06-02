import pandas as pd
from shapely.geometry import Polygon
from shapely import affinity

filename = 'great(1).csv'

print(f"Checking overlaps for N=16 in {filename}...")

# Geometry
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

try:
    df = pd.read_csv(filename)
    
    # Filter N=16
    n16 = df[df['id'].str.startswith('016_')].copy()
    
    if len(n16) != 16:
        print(f"ERROR: Found {len(n16)} rows for N=16. Expected 16.")
    
    print("Parsing coordinates...")
    for col in ['x', 'y', 'deg']:
        n16[col] = n16[col].apply(clean_val)
        
    polys = []
    ids = n16['id'].values
    
    overlap_found = False
    
    for i, r in n16.iterrows():
        p = get_tree_poly(r['x'], r['y'], r['deg'])
        polys.append(p)

    print("Checking intersections...")
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            p1 = polys[i]
            p2 = polys[j]
            # Buffer -1e-6 roughly simulates strict inequality if needed, or just check intersection area
            if p1.intersects(p2):
                intersection = p1.intersection(p2)
                if intersection.area > 1e-6:
                    print(f"OVERLAP FOUND between {ids[i]} and {ids[j]}! Area: {intersection.area}")
                    overlap_found = True
                    
    if not overlap_found:
        print("SUCCESS: No overlaps found for N=16.")
    else:
        print("FAILURE: Overlaps detected.")

except Exception as e:
    print(f"Error: {e}")

import pandas as pd

filename = 'great(1).csv'
print(f"Checking {filename}...")

try:
    with open(filename, 'r') as f:
        lines = f.readlines()
        print(f"Total lines (raw): {len(lines)}")
        
    df = pd.read_csv(filename)
    print(f"Total rows (pandas): {len(df)}")
    
    # Check for duplicate IDs
    duplicates = df[df.duplicated('id', keep=False)]
    if not duplicates.empty:
        print("\nDUPLICATE IDs FOUND:")
        print(duplicates['id'].value_counts())
        print(duplicates)
    else:
        print("\nNo duplicate IDs found.")
        
    # Check counts per N
    df['N'] = df['id'].apply(lambda x: int(str(x).split('_')[0]))
    expected_counts = {n: n for n in range(1, 201)}
    
    errors = False
    for n in range(1, 201):
        count = len(df[df['N'] == n])
        if count != n:
            print(f"Count mismatch for N={n}: Found {count}, Expected {n}")
            errors = True
            
    if not errors:
        print("\nAll N counts are correct (1 to 200).")

except Exception as e:
    print(f"Error: {e}")

import sys

Q = 3329
m_26 = 20159
m_24 = 5040

errors = 0

for b in range(3329):
    for w in range(3329):
        x = b * w
        exact = x % Q
        
        # Method 1: k=26 with proper rounding
        # t = (x * 20159 + 2^25) >> 26
        q1 = (x * m_26 + (1 << 25)) >> 26
        r1 = x - q1 * Q
        
        # The result might be in [-Q/2, Q/2]. Let's shift it to [0, Q-1]
        if r1 < 0:
            r1 += Q
        elif r1 >= Q:
            r1 -= Q
            
        if r1 != exact:
            errors += 1
            if errors < 10:
                print(f"Error at b={b}, w={w}, x={x}: r1={r1}, exact={exact}, q1={q1}")

print(f"Total Errors: {errors}")

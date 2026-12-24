from itertools import product

M = [[47, -77, -85],
     [-49, 78, 50],
     [57, -78, 99]]
DET = 6297
# adj(M) = cofactor transpose
ADJ = [[11622, 14253, 2780],
       [7701, 9498, 1815],
       [-624, -723, -107]]

outputs = []
with open('/home/scop/.hermes/cache/scratch/htb-quantum-safe/crypto_quantum_safe/output.txt') as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        # parse (a, b, c)
        line = line.strip('()')
        parts = [int(x) for x in line.split(',')]
        outputs.append(tuple(parts))

print("num outputs:", len(outputs))

def mat_vec_row_mul(o, adj):
    # o is row vector (1x3), adj is 3x3 -> row vector
    v0 = o[0]*adj[0][0] + o[1]*adj[1][0] + o[2]*adj[2][0]
    v1 = o[0]*adj[0][1] + o[1]*adj[1][1] + o[2]*adj[2][1]
    v2 = o[0]*adj[0][2] + o[1]*adj[1][2] + o[2]*adj[2][2]
    return (v0, v1, v2)

solutions = []
for r in product(range(11), repeat=3):
    ok = True
    flag_chars = []
    for o in outputs:
        orr = (o[0]-r[0], o[1]-r[1], o[2]-r[2])
        num = mat_vec_row_mul(orr, ADJ)
        if num[0] % DET != 0 or num[1] % DET != 0 or num[2] % DET != 0:
            ok = False
            break
        v = (num[0]//DET, num[1]//DET, num[2]//DET)
        c, x, y = v
        if not (32 <= c <= 126):
            ok = False
            break
        if not (0 <= x <= 100 and 0 <= y <= 100):
            ok = False
            break
        flag_chars.append(chr(c))
    if ok:
        solutions.append((r, ''.join(flag_chars)))

print("solutions:", len(solutions))
for r, flag in solutions:
    print("r =", r)
    print("FLAG =", flag)

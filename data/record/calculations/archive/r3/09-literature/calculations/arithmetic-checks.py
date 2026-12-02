"""Exact finite checks illustrating the arithmetic source comparison.

Run: python3 calculations/arithmetic-checks.py
Output is deterministic JSON. No floating-point arithmetic or external packages.
These checks illustrate two finite claims; they do not validate the general proof.
"""
import itertools
import json

n, H, L = 3, 3, 6
base = L * H
modulus = base ** n
vectors = sorted(set(itertools.permutations((0, 1, 2))))
assert all(sum(x*x for x in v) == 5 for v in vectors)
encode = lambda v: sum(x * base**i for i, x in enumerate(v))
S = sorted(map(encode, vectors))
weights = [(a,b) for a in range(1,L) for b in range(1,L) if a+b <= L]
relations = [(a,b,x,y,z) for a,b in weights for x,y,z in itertools.product(S,repeat=3)
             if ((a+b)*y-a*x-b*z) % modulus == 0]
nonconstant = [r for r in relations if len(set(r[2:])) > 1]
assert not nonconstant

ap_example = (0,1,3)
ap_counterexamples = [(x,y,z) for x,y,z in itertools.product(ap_example,repeat=3)
                      if x+z == 2*y and len({x,y,z}) > 1]
assert not ap_counterexamples
assert 3*1 == 2*0 + 1*3

# Enumerate GL(2,F_2) and its conjugacy classes independently.
def mm(a,b):
    return tuple(sum(a[2*i+k]*b[2*k+j] for k in range(2)) % 2
                 for i in range(2) for j in range(2))

identity = (1,0,0,1)
group = [m for m in itertools.product(range(2),repeat=4)
         if (m[0]*m[3]-m[1]*m[2]) % 2 == 1]
inv = {g:next(h for h in group if mm(g,h)==identity) for g in group}
classes = []
remaining = set(group)
while remaining:
    representative=min(remaining)
    conjugates={mm(mm(g,representative),inv[g]) for g in group}
    classes.append(sorted(conjugates))
    remaining -= conjugates
assert len(group)==6 and sorted(map(len,classes)) == [1,2,3]

# Monic quadratics over F_2 with nonzero constant are X^2+aX+1.
# If a=0, this is (X+1)^2. If a=1, its derivative is 1, hence squarefree.
labels = [{'coefficients_constant_first':[1,a,1], 'squarefree': bool(a)} for a in (0,1)]
assert sum(x['squarefree'] for x in labels) == 1

print(json.dumps({
    'weighted_sphere': {
        'n':n,'H':H,'L':L,'base':base,'modulus':modulus,
        'squared_norm':5,'vectors':vectors,'encoded_set':S,
        'weight_pairs':len(weights),'triples_per_weight':len(S)**3,
        'congruences_checked':len(weights)*len(S)**3,
        'solutions':len(relations),'nonconstant_solutions':nonconstant,
        'checks_passed':True},
    'ordinary_AP_avoidance_is_insufficient': {
        'set':ap_example,'nonconstant_APs':ap_counterexamples,
        'weighted_relation':'3*1 = 2*0 + 1*3'},
    'GL2_F2': {
        'group_order':len(group),'conjugacy_class_sizes':sorted(map(len,classes)),
        'irreducible_character_count_by_conjugacy_classes':len(classes),
        'monic_degree2_nonzero_constant_polynomials':labels,
        'squarefree_label_count':sum(x['squarefree'] for x in labels)}
},indent=2))

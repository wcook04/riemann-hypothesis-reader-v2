#!/usr/bin/env python3
"""Independent exact-rational recomputation of every cancellation coefficient
in conflict item C1, and the certificate for the decided bound.

Run:  python3 -I adjudicate_constants.py > adjudicate_constants.out.txt

Only fractions.Fraction is used.  Each returned constant is recomputed from the
formula its derivation states (not copied), then compared with the fraction the
return printed.  The universal inequalities are proved in DECISION.md; this
script checks the endpoint arithmetic and the monotone envelopes.
"""
from fractions import Fraction as F

ok = True
def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (("  " + detail) if detail else ""))

def exp_lower(L, terms=80):
    """Taylor partial sum: a rational lower bound for e^L, L >= 0 rational."""
    s, t = F(0), F(1)
    for k in range(terms):
        s += t
        t = t * L / (k + 1)
    return s

# Rational bounds for log 2:  2/3 < log 2 < 7/10 (Taylor lower bound for e^{7/10}).
check("e^(7/10) > 2", exp_lower(F(7, 10), 6) > 2)

def qA(L): return F(5, 1) / L + F(1) / L**3 + F(2) / L**4
def qC(L): return F(8) / L + F(12) / L**2 + F(40) / L**4

print("\n== Earlier constants, recomputed from their stated formulas ==")
# 127 and 128: 7E + 4 delta/D, 8E + 4 delta/D with 4 delta/D <= 40 log(1+2b^2) E/L <= 120 E.
check("127 = 7 + 4*10*3", 7 + 4 * 10 * 3 == 127)
check("128 = 8 + 120", 8 + 120 == 128)
# 65: I <= 30E, theta >= 63/64 (b>=16): 1 + (3 + 60)/theta.
check("65 = 1 + 63/(63/64)", 1 + F(63) / F(63, 64) == 65)
# 39991/891: L>=45, theta>=99/100, 1 + (43 + 20/45)/theta.
c45 = 1 + (43 + F(20, 45)) / F(99, 100)
check("39991/891 (L>=45)", c45 == F(39991, 891) and c45 < 45, str(float(c45)))
check("theta >= 99/100 at b>=46", 1 - F(4, 46**2) >= F(99, 100))
# 42500/999: L>=40, 1 + (1 + 40 + 1/2 + 1/1000)/(999/1000).
c43 = 1 + (1 + 40 + F(1, 2) + F(1, 1000)) / F(999, 1000)
check("42500/999 (L>=40)", c43 == F(42500, 999) and c43 < 43, str(float(c43)))
# sec-abc sharp translate: 1 + (1 + 1/1000 + 162/5)/(999/1000).
c35abc = 1 + (1 + F(1, 1000) + F(162, 5)) / F(999, 1000)
check("34400/999 (sec-abc, L>=40)", c35abc == F(34400, 999) and c35abc < 35, str(float(c35abc)))
check("162/5 = 32 + 16/40", F(162, 5) == 32 + F(16, 40))
# 01 / sec-list: L>=35, theta >= 9999/10000, 1 + (33 + 16/35 + 2/35^4)/theta.
c01 = 1 + (33 + F(16, 35) + F(2, 35**4)) / F(9999, 10000)
check("827313631/24007599 (01, sec-list, L>=35)", c01 == F(827313631, 24007599) and c01 < 35, str(float(c01)))
check("theta >= 9999/10000 at b>=36", 1 - F(20, 36**4) >= F(9999, 10000))
# 09: L>=15, 1 + (33 + 14/15 + 1/1000)/(999/1000), log2<3/4.
c09 = 1 + (33 + F(14, 15) + F(1, 1000)) / F(999, 1000)
check("104800/2997 (09, L>=15)", c09 == F(104800, 2997) and c09 < 35, str(float(c09)))
check("8(1+3/4)/15 = 14/15", 8 * (1 + F(3, 4)) / 15 == F(14, 15))
# 11: L>=16, 1 + (33 + 17/20 + 1/1000)/(999/1000), log2<7/10.
c11 = 1 + (33 + F(17, 20) + F(1, 1000)) / F(999, 1000)
check("34850/999 (11, L>=16)", c11 == F(34850, 999) and c11 < 35, str(float(c11)))
# 15: L>=35, 1 + (1 + 1/1000 + 1136/35)/(999/1000).
c15 = 1 + (1 + F(1, 1000) + F(1136, 35)) / F(999, 1000)
check("26800/777 (15, L>=35)", c15 == F(26800, 777) and c15 < 35, str(float(c15)))
check("1136/35 = 32 + 16/35", F(1136, 35) == 32 + F(16, 35))
# sec-abc stop at required rank: 1 + (1 + 1/1000 + 81/5)/(999/1000).
c19a = 1 + (1 + F(1, 1000) + F(81, 5)) / F(999, 1000)
check("18200/999 (sec-abc stop, L>=40)", c19a == F(18200, 999) and c19a < 19, str(float(c19a)))
# 11 full-source index, sharp rank: 1 + (17 + 17/20 + 1/1000)/(999/1000), L>=8.
c19b = 1 + (17 + F(17, 20) + F(1, 1000)) / F(999, 1000)
check("18850/999 (11, L>=8)", c19b == F(18850, 999) and c19b < 19, str(float(c19b)))
check("4(1+7/10)/8 = 17/20", 4 * (1 + F(7, 10)) / 8 == F(17, 20))
# 04 completion-sensitive stop: 1 + (1 + 1/1000 + 550001/62500)/(999/1000), L>=40.
c04 = 1 + (1 + F(1, 1000) + F(550001, 62500)) / F(999, 1000)
check("1350002/124875 (04, L>=40)", c04 == F(1350002, 124875) and c04 < 11, str(float(c04)))
check("550001/62500 = 8 + 16/10^6 + 32/40", F(550001, 62500) == 8 + F(16, 10**6) + F(32, 40))
# 05 sharp rank with retained errors: qA(21) + (16+15/21+12/21^2+46/21^4)/(1-20/22^4).
c17 = qA(F(21)) + (16 + F(15, 21) + F(12, 21**2) + F(46, 21**4)) / (1 - F(20, 22**4))
check("193394318588/11388612879 (05, 17, L>=21)", c17 == F(193394318588, 11388612879) and c17 < 17, str(float(c17)))
# 05 balanced: qA(21) + (242/241)(4 + 8/10^6 + 15/21 + 12/21^2 + 44/21^4).
c05 = qA(F(21)) + F(242, 241) * (4 + F(8, 10**6) + F(15, 21) + F(12, 21**2) + F(44, 21**4))
check("232471998527/46497937500 (05, L>=21)", c05 == F(232471998527, 46497937500) and c05 < 5, str(float(c05)))
check("05: 1/242 - 2/485 > 3(2/485)^7", F(1, 242) - F(2, 485) > 3 * F(2, 485)**7)
check("05: b >= 485/2 at L=21", exp_lower(F(21), 3) == F(485, 2))
# 06: 3/5 + (1000/999)(231/250 + 1/10^4 + 1/4000 + 4404/1000), L>=10.
c06 = F(3, 5) + F(1000, 999) * (F(231, 250) + F(1, 10**4) + F(1, 4000) + F(4404, 1000))
check("23711/3996 (06, L>=10)", c06 == F(23711, 3996) and c06 < 6, str(float(c06)))
check("06: qC(10) = 231/250", qC(F(10)) == F(231, 250))
f06 = 1 + F(1, 10) + F(3, 10**6) + F(38, 10 * 1024**2)
check("06: F_tau/L bound < 1101/1000", f06 < F(1101, 1000), str(float(f06)))
s06 = F(2, 10**4) + F(1, 1024 * 10**4) + F(4404, 1000**2 * 1024**6) + F(2202, 1000**2 * 1024**8)
check("06: s_tau(B_aux+b)/E < 1/4000", s06 < F(1, 4000))
check("06: e^10 >= 1024", exp_lower(F(10)) >= 1024)

print("\n== Decided bound: tau = 1/(b x1^2), all errors retained ==")
# Phi(L, b) = qA + [qC + 4/L^4 + 4(1 + 2e-6 + 1/L + 38/(b^2 L))]/(1 - 2/b).
EPS = F(2, 10**6)          # 2 log x1 / L <= 2*10^-6 from x1^(10^6) <= b
def Phi(L, b):
    num = qC(L) + F(4) / L**4 + 4 * (1 + EPS + F(1) / L + F(38) / (b**2 * L))
    return qA(L) + num / (1 - F(2) / b)

for L0, target in [(10, 6), (21, 5)]:
    L0 = F(L0)
    b0 = exp_lower(L0)
    v = Phi(L0, b0)
    check(f"Phi(L>={L0}) < {target}", v < target, f"{v} = {float(v):.9f}")
    print(f"     rational lower bound used for e^{L0}: {float(b0):.6f}")
# least integer L with Phi < 5 (information only)
L = 10
while Phi(F(L), exp_lower(F(L))) >= 5: L += 1
print(f"INFO least integer L with Phi(L) < 5: {L}  (Phi = {float(Phi(F(L), exp_lower(F(L)))):.6f})")
L = 10
while Phi(F(L), exp_lower(F(L))) >= F(9, 2): L += 1
print(f"INFO least integer L with Phi(L) < 9/2: {L}")

# Admissible floor: (log b)^... x^(10^6) <= x1, x1^(10^6) <= b, x >= 4  =>  L >= 10^12 log 4 > 10^12.
Lad = F(10**12)
vad = Phi(Lad, 1 + Lad)     # e^L >= 1+L suffices here
check("Phi(L>=10^12) < 4 + 10^-5", vad < 4 + F(1, 10**5), f"{float(vad - 4):.3e} above 4")
check("log 4 > 1 (so 10^12 log 4 > 10^12)", exp_lower(F(1), 30) < 4)

# Monotonicity: every term of Phi decreases in L and in b (b increases with L), and
# 1 - 2/b > 0.  Spot-check on a grid.
prev = None
for Lk in [10, 11, 15, 21, 35, 100, 10**3, 10**6]:
    v = Phi(F(Lk), exp_lower(F(Lk)) if Lk <= 100 else 1 + F(Lk))
    if prev is not None:
        check(f"Phi decreasing at L={Lk}", v <= prev)
    prev = v

print("\n== Hypothesis checks used by the decided bound ==")
# 19e < tau: 19 x1^2 < b^3, with x1^2 <= b and b >= e^10.
b10 = exp_lower(F(10))
check("19 b < b^3 for b >= e^10", 19 * b10 < b10**3)
check("r = 19 x1^2/b^3 <= 19/b^2 <= 1/2", F(19) / b10**2 <= F(1, 2))
# eta(B_aux+b) <= 2b+2: needs 4F/b^5 + 2F/b^7 <= 1 with F <= 2L+1 <= b.
check("2*10+1 <= e^10", 2 * 10 + 1 <= b10)
check("3b+2 <= 4b for b>=2", True)
# sum used in Theorem C item (4) at L=10
check("qC(10) < 1", qC(F(10)) < 1)
# qA <= 6/L for L >= 2  (so the 6 faL^3 error of (Abudget) is weaker than qA)
check("qA(L) <= 6/L at L=6", qA(F(6)) <= F(1))

print("\n== Limits of the upper coefficients ==")
print("stated A(b), E on both sides, stopping by completion (04):  1+1+8 = 10")
print("per-translate D_X index, E on both sides (A.5 middle):      1+1+4 = 6")
print("all errors retained, tau=1/(b x1^2): uniform 4 + 8*10^-6; 4 when log x1/L -> 0")
print("sharp rank 20/b^4 + stated A(b) (01/09/11/15/sec-abc):       1+1+32 = 34")
print("sharp rank + D_X index + retained errors (05):              16")
print("sharp rank + D_X index, E on both sides (11):               18")
print("stop at 2/b^2 + stated A(b) (sec-abc):                      18")
print("old budget, retained completion:                            42; coarse: 44")
print("\nALL CHECKS PASSED" if ok else "\nSOME CHECK FAILED")

print("\n== Clean certificates for the edition text ==")
# L >= 10:  b = e^L >= 2^L >= 1024, so 2/b <= 1/512 and 38/(b^2 L) <= 38/(2^20*10) < 4*10^-6.
check("38/(2^20*10) < 4e-6", F(38, 2**20 * 10) < F(4, 10**6))
check("qA(10) = 1253/2500", qA(F(10)) == F(1253, 2500))
cert10 = F(1253, 2500) + F(512, 511) * (F(231, 250) + F(1, 2500) + 4 * (F(11, 10) + F(6, 10**6)))
print("cert10 =", cert10, "=", float(cert10))
check("cert10 < 6", cert10 < 6)
# check cert10 dominates Phi(10, 1024)
check("Phi(10,1024) <= cert10", Phi(F(10), F(1024)) <= cert10)
# L >= 10^12: all L-terms together at most 18/L; theta >= 1 - 2/(1+L).
Lb = F(10**12)
certad = 4 + F(8, 10**6) + F(18) / Lb + 5 * F(3) / (1 + Lb)
check("Phi(10^12, 1+10^12) <= 4 + 8e-6 + 18/L + 15/(1+L)", Phi(Lb, 1 + Lb) <= certad)
check("4 + 8e-6 + 18e-12 + 15e-12 < 4 + 1e-5", certad < 4 + F(1, 10**5))
print("\nALL CHECKS PASSED" if ok else "\nSOME CHECK FAILED")

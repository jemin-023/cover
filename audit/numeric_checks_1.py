"""Numeric cross-checks of closed-form numbers quoted in 02_math/*.md and swarm/optim/theory.md.
Pure python/numpy, no randomness except where stated. Run: python3 -I audit/numeric_checks_1.py"""
import itertools, math
import numpy as np

print("== 02 Cor 2a: rho and w~ ==")
p = np.array([.6,.1,.1,.1,.1]); tau = np.array([6,1,1,1,1.])  # tau_k = E n_k/b ∝ n_k
def rho(q):
    r = np.zeros(5)
    for I in itertools.product([0,1], repeat=5):
        pr = np.prod([q[k] if I[k] else 1-q[k] for k in range(5)])
        s = sum(p[k]*I[k] for k in range(5))
        if s>0:
            for k in range(5): r[k]+=pr*p[k]*I[k]/s
    return r
r1 = rho([1,1,1,1,1]); w1 = tau*r1/np.sum(tau*r1)
print("q=1: w~ =", w1.round(4), "sum tau^2p check n^2:", (p**2/np.sum(p**2)).round(4))
r2 = rho([1,.5,.5,.5,.5]); w2 = tau*r2/np.sum(tau*r2)
print("others half time: rho0 =", r2[0].round(4), " w~0 =", w2[0].round(4), "w~ others =", w2[1:].round(5))
print("amplification over nominal 0.6:", (w2[0]/0.6).round(3), " over uniform 0.2:", (w2[0]/0.2).round(3))
pi = np.ones(5)/5
print("chi2(w~||uniform pi), q=1:", np.sum((w1-pi)**2/pi).round(4), " half-avail:", np.sum((w2-pi)**2/pi).round(4), " (04 table says 3.52)")
print("chi2 vs pi=p (data share), half-avail:", np.sum((w2-p)**2/p).round(4))

print("\n== 03 split-batch contraction ratio ==")
a=1-0.025; T=40
print("true/estimate =", ((1-a**(2*T))/(1-a**2))/T)

print("\n== 04 Thm1 example K=5 ==")
tau2=1.0; v=np.ones(4)*tau2; pi_k=0.2
lam=tau2/(tau2+v); w=1/(v+tau2); Wm=w.sum(); Lam_m=np.sum(0.2*(1-lam))
print("omega_max =", pi_k+Lam_m/(1+tau2*Wm))

print("\n== 08 T1a table: omega from nu and phibar ==")
nu=np.array([.298,.256,.217,.136,.093]); phib=np.array([.21,.40,.62,.91,.98])
om=nu*phib/np.sum(nu*phib); print("omega =", om.round(4), " sum nu =", nu.sum())
print("||nu-pi||^2 =", np.sum((nu-.2)**2).round(5), "  ||omega-pi||^2 at eta h=.12:", np.sum((om-.2)**2).round(5))

print("\n== 08 §1 row 9 payload / heterogeneity ratio ==")
print("368640*4/1e6 =", 368640*4/1e6, " MB;  0.0975/0.0193 =", 0.0975/0.0193)

print("\n== 08 §6 reading: ratio ranges from table ==")
X=[.32,.35,.31,.16,.25]; H=[.78,.75,.71,.44,.70]
S1c=[1.17,1.02,1.05,1.01,1.24]; S1t=[1.14,1.34,1.26,.99,1.19]
print("S1 vs COVER range", min(S1c), max(S1c), " S1 vs top-only range", min(S1t), max(S1t), "(text says 1.14-1.34)")
print("1/X:", [round(1/x,2) for x in X], " 1/H:", [round(1/x,2) for x in H])

print("\n== theory O2/O2b: phi, n_eff, 80x remark ==")
def S(a,x): u=1-x; return sum(u**i for i in range(a))
def Q(a,x): u=1-x; return sum(u**(2*i) for i in range(a))
def phi(a,x): return S(a,x)/a
x=.045
for a in [1,2,4,10,20,40]:
    print(a, "n_eff", round(S(a,x)**2/Q(a,x),3), " phi*Q/S^2", round(phi(a,x)*Q(a,x)/S(a,x)**2,5))
print("ratio a=1 / a=40 of phi Q/S^2:", (1)/(phi(40,x)*Q(40,x)/S(40,x)**2))
steps=[40,20,10,4,2]; pi5=np.ones(5)/5
q=np.array([pi5[i]*phi(a,x) for i,a in enumerate(steps)]); pk=np.array([S(a,x)**2/Q(a,x) for a in steps])
t=q/pk; eps=(np.sum(pk*t))**2/(np.sum(pk)*np.sum(pk*t**2)); print("COVER efficiency steps (40,20,10,4,2) at x=.045:", round(eps,4))
# worst-case efficiency of sample weights over a grids
worst=1
for xx in np.linspace(0.01,1,60):
    for combo in itertools.combinations_with_replacement([1,2,3,5,10,20,40,80],3):
        qq=np.array([S(a,xx) for a in combo]); pp=np.array([S(a,xx)**2/Q(a,xx) for a in combo])
        e=(qq.sum())**2/(pp.sum()*np.sum(qq**2/pp)); worst=min(worst,e)
print("worst sample-weight efficiency on grid (x<=1):", round(worst,4), " claim >= 8/9 =", round(8/9,4))

print("\n== theory O5b / O5c numbers ==")
t0,t=1,30; W=t-t0+1; kap=(t/W**2)*sum((2*(m-t0)+1)/m for m in range(t0,t+1)); print("kappa(1,30)=",kap)
for p_ in [0,2,4,8]: print(p_, 2*(p_+1)/(2*p_+1), (2*p_+1)/(p_+1)**2)
print("4(1-ln2)=",4*(1-math.log(2)))
print("\n== 07 Prop 7.5 numbers ==")
def RHB(b,ah): return (1-b)*(2*(1+b)-ah)/(ah*(1+b))
print([round(RHB(b,0.1*(1-b)),3) for b in [0,.5,.9]], "(claim 19, 19.67, 19.95 at alpha_eff h = .1)")
print(round(RHB(0,1.5),3), round(RHB(.2,1.5),3), "(claim .33 -> .40)")
print("\n== 07 Prop 7.4: threshold R^2 > r/(n-1) ==")
print("ok algebra: (1-R2)(n-1)/(n-r-1) < 1 <=> R2 > r/(n-1)")
print("\n== 03 §8 comm ==", 256*48, 256*48*4)
print("\n== 07 7.5 excess:", (0.703546-0.699915)/0.699915)

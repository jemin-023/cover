"""Independent algebra, adversarial cases and operation accounting. No project imports."""
from pathlib import Path
import itertools
import json
import sys
OUT=Path(__file__).resolve().parents[1]
ROOT=OUT/'source'
sys.path.insert(0,str(OUT.parent/'_deps'))
import numpy as np
import sympy as sp
from scipy.linalg import solve_discrete_lyapunov

rng=np.random.default_rng(20261027)
RESULT={}

def record(name,**kw):
    def cv(x):
        if isinstance(x,np.ndarray): return x.tolist()
        if isinstance(x,np.generic): return x.item()
        if isinstance(x,dict): return {k:cv(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)): return [cv(v) for v in x]
        return x
    RESULT[name]=cv(kw)
    print(name,json.dumps(RESULT[name]))

def shares(p,q):
    out=np.zeros(len(p))
    for mask in itertools.product([0,1],repeat=len(p)):
        mask=np.array(mask)
        prob=np.prod(np.where(mask,q,1-q))
        if np.sum(mask*p): out+=prob*mask*p/np.sum(mask*p)
    return out

def cap(p,gamma):
    p=np.asarray(p,float); lo=0.; hi=1/p.min()
    for _ in range(100):
        mid=(lo+hi)/2
        if np.minimum(mid*p,gamma/len(p)).sum()<1: lo=mid
        else: hi=mid
    return np.minimum(hi*p,gamma/len(p))

def main():
    p=rng.dirichlet(np.ones(5)); Bs=rng.normal(size=(5,4,2));As=rng.normal(size=(5,2,3))
    B=np.einsum('k,kij->ij',p,Bs);A=np.einsum('k,kij->ij',p,As)
    err=sum(p[k]*Bs[k]@As[k] for k in range(5))-B@A
    rhs=sum(p[k]*(Bs[k]-B)@(As[k]-A) for k in range(5))
    bound=np.sqrt(sum(p[k]*np.linalg.norm(Bs[k]-B)**2 for k in range(5))*sum(p[k]*np.linalg.norm(As[k]-A)**2 for k in range(5)))
    record('factor_covariance',identity_error=np.linalg.norm(err-rhs),bound_slack=bound-np.linalg.norm(err),zero_without_agreement='Set every A_k=A and unequal B_k; covariance error is zero.')
    p=np.array([.6,.1,.1,.1,.1]);rho=shares(p,np.array([1,.5,.5,.5,.5]));eff=p*rho/(p@rho)
    record('dominance',rho=rho,epoch_effective=eff,all_present=p*p/(p@p),testbed_steps_per_sample=np.array([40,20,10,4,2])/np.array([2000,800,600,400,200]),
           finite_eta_quadratic_fixedpoint=.2/(.19+.2),first_order_surrogate_fixedpoint=.5,
           zero_availability_share=shares(np.array([.5,.5]),np.array([1.,0.])))
    v=np.array([.2,3.,.7,1.4]);pi=np.array([.1,.2,.3,.15,.25]);t2=.8;J=np.arange(4)
    w=1/(v+t2);lam=t2/(v+t2);deleg=1-np.sum(pi[J]*lam)
    omega=pi[J]*lam+deleg*w/w.sum()
    KKT=np.block([[2*np.diag(v+t2),np.ones((4,1))],[np.ones((1,4)),np.zeros((1,1))]])
    sol=np.linalg.solve(KKT,np.r_[2*t2*pi[J],1])[:4]
    candidate=np.array([.8,.05,.1,.05]);risk=lambda a: t2*(np.sum((a-pi[J])**2)+pi[4]**2)+np.sum(v*a*a)
    ceiling=pi[0]+(deleg-pi[0]*(1-lam[0]))/(1+t2*w[1:].sum())
    op=np.r_[omega,0.]
    record('eb_blup',omega=omega,kkt_error=np.max(abs(sol-omega)),excess_identity_error=risk(candidate)-risk(omega)-np.sum((v+t2)*(candidate-omega)**2),
           covariance_formula=t2*pi[4]**2+sum(pi[J]**2*lam*v)+deleg**2/w.sum(),risk=risk(omega),
           ceiling0=ceiling,misweight_l1=np.sum(abs(op-pi)),bound_2Lambda=2*deleg,
           tau_zero_counterexample='tau^2=0, pi=(.5,.5), v=(epsilon,2epsilon): omega=(2/3,1/3) for every epsilon; does not converge to pi.')
    # Independently solve posterior covariance on [mu,g_1,...,g_K] via a diffuse proper prior.
    K=5;prior=np.full((K,K),1e7)+t2*np.eye(K);cov=prior[:,J]
    post=prior-cov@np.linalg.solve(prior[np.ix_(J,J)]+np.diag(v),cov.T)
    record('eb_gaussian_covariance',posterior_target_variance=pi@post@pi,flat_limit=risk(omega))
    # Full dropout aggregate bound with both mean and variance changes, not just weights.
    worst=0
    for _ in range(400):
        vv=rng.uniform(.1,3,4);tt=rng.uniform(.1,2);pp=rng.dirichlet(np.ones(4));j=int(rng.integers(4))
        va=vv.copy();va[j]+=rng.uniform(.1,4)
        def om(vs):
            ww=1/(vs+tt);ll=tt*ww
            return pp*ll+(1-np.sum(pp*ll))*ww/ww.sum()
        wa,wp=om(va),om(vv);M=rng.normal(size=(4,3));y=rng.normal(size=3);gain=.7
        ga=wa@M;Mp=M.copy();Mp[j]+=gain*(y-M[j]);gp=wp@Mp
        bound=wp[j]*gain*np.linalg.norm(y-M[j])+wa[j]*abs(va[j]-vv[j])/tt*np.linalg.norm(M-ga)
        worst=max(worst,np.linalg.norm(gp-ga)/bound)
    record('dropout_bound',largest_full_aggregate_ratio=worst,edge='Requires tau^2>0; fresh observation noise does not vanish merely because theta stops.')
    # Counterexample to ignoring memory snapshot error.
    record('departure_snapshot',theta=0,snapshot=0,true_gradient=0,memory=1,claimed_first_order_error=0,actual_error=-1,
           protected_radius_example=np.sqrt(64*(.5-.1)/2),zero_kappa='Infinite if P<=tau^2; empty if P>tau^2')
    # History transmits another block even when the estimator reads only its own reports.
    b=rng.normal(size=(20000,2));eta=.1;c=.5
    x=-eta*b[:,0];z=-eta*b.mean(axis=1)
    r0=b[:,0];r1=x+c*z+b[:,0]
    zhat=(r1-(1-eta)*r0)/c
    pred=-eta*r0+c*zhat-zhat/eta
    truth=x+c*z+b.mean(axis=1)
    record('adaptive_history',mse=np.mean((pred-truth)**2),static_claimed_floor=.5,
           model='F_k(x,z)=(x^2+z^2)/2+c*x*z+b_k*(x+z), b_k iid N(0,1), c=.5; theta0=0, one exact gradient step, observe covering lower reports at t=0,1.')
    # All-reports bound cannot condition only on t if other observed blocks are informative.
    z=rng.normal(size=(20000,2));e=.1*rng.normal(size=(20000,2))
    low=z+e;mid=z
    target=low.mean(axis=1);pred=low[:,0]+.5*(mid[:,1]-mid[:,0])
    record('intermediate_block',risk_exact=.005,mc=np.mean((pred-target)**2),top_only_claimed_bound=.2525,
           model='beta_b=z+e, beta_middle=z, beta_top independent; Var(e)=.01, two clients, only client 1 reports b; both report middle and top.')
    # Nonlinear predictability with zero covariance disproves non-Gaussian no-information inference.
    x=rng.normal(size=200000); y=x*x-1
    record('non_gaussian_crossblock',covariance_estimate=np.mean(x*y),linear_residual_exact=2,nonlinear_mse=np.mean((y-(x*x-1))**2))
    # Non-isotropic and singular top covariance, tested by direct Gaussian draws.
    M=np.array([[1,0,0],[2,0,0],[.6,1,0],[-.4,0,2.]])
    S=M@M.T;A=S[2:,:2]@np.linalg.pinv(S[:2,:2]);Q=S[2:,2:]-A@S[:2,2:]
    z=rng.normal(size=(150000,3))@M.T;res=z[:,2:]-z[:,:2]@A.T
    record('borrowing_singular',top_rank=np.linalg.matrix_rank(S[:2,:2]),oracle_trace=np.trace(Q),mc=np.mean(np.sum(res*res,axis=1)),
           common_mean_original_variance=1/4,common_mean_conditioned_variance=(1-.8**2)/4)
    # Regression risk from fresh held-out designs; includes noiseless interpolation edge.
    B=np.array([[.3,.9,-.2],[1.,-.4,.2]]);noise=np.array([.2,.6]);rr=3
    reg=[]
    for n in [1,7,15]:
        errs=[]
        for _ in range(12000):
            U=rng.normal(size=(rr,n));Z=B@U+rng.normal(size=(2,n))*np.sqrt(noise[:,None]);u=rng.normal(size=rr)
            z=B@u+rng.normal(size=2)*np.sqrt(noise)
            errs.append(np.sum((z-Z@np.linalg.pinv(U)@u)**2))
        expected=noise.sum()*(n-1)/(n-rr-1) if n>=rr+2 else np.sum(B*B)*(1-n/rr)+noise.sum()*(rr-1)/(rr-n-1)
        reg.append(dict(n=n,formula=expected,mc=np.mean(errs),se=np.std(errs,ddof=1)/np.sqrt(len(errs))))
    U=rng.normal(size=(rr,rr));u=rng.normal(size=rr)
    record('plugin_regression',cases=reg,noiseless_n_equals_rank_error=np.linalg.norm(B@u-B@U@np.linalg.pinv(U)@u),
           guard_note='An expected OLS risk threshold is not a confidence guarantee for a selected noisy LOOCV ridge fit.')
    # Lyapunov solution independent of AR(2) closed-form implementation.
    hb=[]
    for alpha,beta,h in [(.1,0,1),(.01,.9,2),(1.5,0,1),(1.5,.2,1)]:
        T=np.array([[1+beta-alpha*h,-beta],[1,0.]])
        cov=solve_discrete_lyapunov(T,np.diag([alpha**2,0]))
        formula=alpha*(1+beta)/(h*(1-beta)*(2*(1+beta)-alpha*h))
        hb.append(dict(alpha=alpha,beta=beta,h=h,lyapunov=cov[0,0],formula=formula))
    be,ae,h=sp.symbols('beta alpha_eff h',positive=True)
    Rh=(1-be)*(2*(1+be)-ae*(1-be)*h)/(ae*(1-be)*h*(1+be))
    record('heavy_ball',cases=hb,fixed_effective_expression=str(sp.simplify(Rh)),fixed_effective_derivative=str(sp.simplify(sp.diff(Rh,be))),
           fixed_effective_0_1_h1=[float(Rh.subs({ae:.1,h:1,be:b})) for b in [0,.5,.9]],beta_one='No stationary covariance with nonzero noise; |beta|<1 required.')
    # Loss units: non-PL stationary point can have positive slack.
    record('loss_units',quadratic_h3_x2=dict(gradient=6,slack=6,lower_bound=36/6,upper_PL=36/6),
           nonPL_counterexample='f(x)=1+cos(x) is 1-smooth and bounded below; grad f(0)=0 but f(0)-inf f=2.',
           nonconservative_block_field='F1=(x^2+z^2)/2, F2=(x^2+z^2)/2+c*x*z; cover x with client1, z with both. Jacobian off-diagonals are 0 and c/2: no scalar surrogate in general.')
    # DL relative error depends on measurement-noise / heterogeneity ratio.
    record('DL_noise',D=64,K=5,tau2=.01,v=1.,relative_sd_unclipped=np.sqrt(2/(64*4))*(1+.01)/.01,
           advertised_noise_free_relative_sd=np.sqrt(2/(64*4)))
    examples=[([.6,.1,.1,.1,.1],1.5),([.75,.125,.125],1.5),([.5,.26,.12,.12],1.2)]
    p=np.array(examples[0][0]);cc=cap(p,1.5);tau=np.array([40,20,20,10,5]);te=cc@tau
    record('cap',examples=[dict(p=p,gamma=g,c=cap(p,g)) for p,g in examples],
           A1=p*tau/(p@tau),A2=tau/tau.sum(),A3=cc*tau/te,A5=cc,tau_eff=te,noise_amplitudes=cc*te/np.sqrt(tau),
           lambda_uniqueness_counterexample='gamma=1, p=(.8,.2): every lambda>=2.5 gives c=(.5,.5). Weights unique, lambda is not.')
    # Design arithmetic, retaining units and what is counted.
    d=768;r=8;L=12;seq=128;vocab=50257
    lin=12*d*d;ap=r*(3*d+d+d+d+d+4*d)
    f=L*(lin+2*seq*d+ap)+d*vocab
    back=lin+4*seq*d+2*ap
    top=f+d*vocab+2*back;full=f+d*vocab+L*back
    perlayer=r*(2304+768+768)
    mem=512*4*768*(34+5*12*512/768)
    record('design',B_floats_per_layer=perlayer,top2_floats=2*perlayer,full_floats=12*perlayer,
           attention_only_top=2*r*(2304+768),attention_only_full=12*r*(2304+768),
           analytic_top_MAC_per_token=top,analytic_full_MAC_per_token=full,analytic_ratio=top/full,
           simplified_transformer_ratio=(1+2/12)/2,wallclock_ratio=43.6/58.1,wallclock_budget_ratio=(top/full)/(43.6/58.1),
           activation_full_GB=mem*12/1e9,activation_top_GB=mem*2/1e9,
           FFA_ideal_full_MAC=5632+4608+1152+1088,FFA_ideal_top_MAC=5632+512+64,
           FFA_ideal_ckpt_MAC=5632+4608+1152+1088+5632,
           actual_dense_gradient_full_MAC=5632+5632+4608,actual_dense_gradient_top_MAC=5632+512,
           ckpt_script_ratio=6.2/18.1,ckpt_weak2_allocated_skip_probability=1-2*6.2/18.1,
           core_full_round_s2_MAC=3*32*15872+5*(53760+54272),core_top_round_s4_MAC=5*32*6144+9*(53760+8192),
           core_full_round_s1_MAC=2*32*15872+3*(53760+54272),core_top_round_s2_MAC=3*32*6144+5*(53760+8192))
    # Independent exact participation enumeration plus same recorded schedule for comparison.
    p=np.array([.5,.2,.15,.1,.05]);av=np.array([1,.9,.8,.6,.5]);cr=np.array([0,.05,.1,.3,.3]);tau=np.array([40,20,10,4,2]);weak=np.array([0,0,0,1,1],bool)
    rows=[]
    for world in ['S2','REV']:
        aa,dd,ss,ww=(av,cr,tau,weak) if world=='S2' else (av[::-1],cr[::-1],tau[::-1],weak[::-1])
        for rule in ['FedAvg-n','FedAvg-unif','A5','FedNova','FedNova+deep']:
            st=ss.copy()
            if rule.endswith('deep'): st[ww]//=2
            qq=aa*(1-dd) if rule.startswith('FedAvg') else aa*(1-dd/st)
            pp=p if rule=='FedAvg-n' else cap(p,1.5) if rule=='A5' else np.full(5,.2)
            prog=st if rule.startswith('FedAvg') else np.ones(5)
            for block in ['top','low']:
                q=qq.copy()
                if block=='low' and not rule.endswith('deep'): q[ww]=0
                exact=shares(pp,q)*prog;exact/=exact.sum()
                accum=np.zeros(5)
                for seed in range(20):
                    rrng=np.random.default_rng(seed)
                    present=rrng.random((200,5))<aa
                    drop=rrng.random((200,5))<dd
                    frac=rrng.random((200,5))
                    run=np.where(drop,np.floor(frac*st),st)
                    ok=present&(~drop if rule.startswith('FedAvg') else run>=1)
                    if block=='low' and not rule.endswith('deep'):ok[:,ww]=False
                    mass=ok*pp;den=mass.sum(1);nz=den>0
                    accum+=(mass[nz]/den[nz,None]*prog).sum(0)
                mc=accum/accum.sum()
                rows.append(dict(world=world,rule=rule,block=block,exact=exact,stored_schedule_recompute=mc))
    record('R4_weights',rows=rows)
    (OUT/'math_design_output.json').write_text(json.dumps(RESULT,indent=2),encoding='utf-8')

if __name__=='__main__':main()

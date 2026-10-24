# Work order k8_pooling
Objective: write and run `code/kill/k8_pooling_toy.py` (numpy only), a linear-Gaussian toy comparing temporal pooling vs cross-sectional shrinkage for estimating a federated target gradient.
Workspace: /home/Jemin/Projects/iitb. Touch ONLY `code/kill/k8_pooling_toy.py` and `code/results/k8_pooling_toy.txt`. Do not modify anything else.

Model (per seed; D=50 coords, K=5 clients, T=2000 rounds, pi = uniform 1/K):
- b_k ~ N(0, tau2*I) fixed, tau2=1. mu_0=0, mu_{t+1} = mu_t + N(0, s2*I). g_{k,t} = mu_t + b_k. Target g_t = mu_t + sum_k pi_k b_k.
- present I_{k,t} ~ Bernoulli(q_k), q = [1, .9, .8, .6, .5]; if present y_{k,t} = g_{k,t} + N(0, v_k*I), v = [0.1, 0.3, 1, 3, 10].
Causal estimators ĝ_t (use data up to t only):
- E1 FedNova: sum_{present} pi_k y_k / sum_{present} pi_k (if nobody present keep previous).
- E2 FedNova+EMA: m_t = beta*m_{t-1} + (1-beta)*E1_t; beta in {0,.5,.8,.9,.95,.98,.99}; report the best beta's MSE and which beta.
- E3 IPW+EMA: sum_{present} pi_k y_k / q_k, then EMA with best beta as in E2.
- E4 KalmanMem-pi: per client, per coordinate scalar Kalman filter of g_{k,t}: predict P += s2 every round; if present update K=P/(P+v_k), m += K(y-m), P=(1-K)P. First observation initialises m=y, P=v_k. ĝ = sum_k pi_k m_k over clients seen so far, renormalised.
- E5 CHORUS: same per-client memories (m_k, P_k) as E4, then empirical-Bayes weights with v_k := P_k: DerSimonian-Laird u_k=1/P_k, mbar=sum u m/sum u, Q=sum_k u_k*||m_k-mbar||^2/D, tau2hat=max(0,(Q-(K-1))/(sum u - sum u^2/sum u)); w_k=1/(P_k+tau2hat), W=sum w, lam_k=tau2hat/(tau2hat+P_k), Lam=sum_k pi_k(1-lam_k), omega_k = pi_k*lam_k + Lam*w_k/W; ĝ = sum omega_k m_k.
- E6 Oracle: exact Kalman filter on the joint state x=(mu, b_1..b_K) per coordinate (coords independent, same matrices): transition mu += N(0,s2), b fixed; prior b_k ~ N(0,tau2), mu_0 = 0 known with variance 1e-8; observation rows for present clients (y_k = mu + b_k + noise v_k). ĝ = posterior mean of mu + sum pi_k b_k.
Metric: MSE = mean over t >= 200 of ||ĝ_t - g_t||^2 / D, averaged over 5 seeds. Grid s2 in {1e-4, 1e-3, 1e-2, 1e-1, 1}.
Output: print and save to code/results/k8_pooling_toy.txt a table: rows E1..E6 (E2/E3 show best beta), columns s2, entries "MSE (ratio to oracle)". Runtime target < 3 min.
Verify command: `cd /home/Jemin/Projects/iitb/code && OMP_NUM_THREADS=1 python3 kill/k8_pooling_toy.py` must run without error and print the table. Sanity: E6 must have the lowest MSE in every column (it is the exact posterior mean); if not, you have a bug — fix it.
Do the work yourself; do not call other agent CLIs or subagents.
Report (max 10 lines): files written, verify result, the table's key numbers, anything left undone. No file contents, no narration.

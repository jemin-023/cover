# Audit of supplied numerical checks

Both updated scripts were read and run as isolated verbatim copies under this AUDIT. Both exit0 and report all PASS; logs and project_checks.json retained. Failure status propagation is fixed. Passing finite model tests does not validate Gaussianity, iid clients, separability, cost, or a universal training claim.

| Check | What it actually tests | Failure power and limits |
|---|---|---|
| identities[1] | One random factor-covariance identity | Can fail if expansion/code wrong; common source expression is not an accuracy test. Now checked with nonzero failure exit. |
| identities[2] | Enumerates participation masks for an epoch-proportional example | Can fail arithmetic; does not validate actual testbed tau proportional to data or a finite-step convergence theorem. |
| identities[3] | Compares two coded weight formulas | Can detect inconsistent algebra; cannot authenticate Donahue–Kleinberg scope or inherited game stability. |
| identities[4] | Limit of one variance at fixed hyperparameters | Can test the conditional ceiling; does not cover K1,estimated tau or manipulation. |
| identities[5] | Gaussian MC, selected naive/fixed/EB linear estimators | Can fail Gaussian risk arithmetic; comparing three estimators cannot prove all-estimator optimality or non-Gaussian bounds. |
| identities[6] | Scalar Riccati fixed-point recursion | Can test stationary scalar filtering; does not calibrate real memory drift. |
| identities[7] | Rearrangement of omega into factorized influence | Can fail algebra; uses the same weights and fixed variance assumptions. |
| identities[8] | Independent constrained quadratic solve versus omega | Useful fixed-linear KKT test; does not prove adaptive nonlinear MMSE. |
| identities[9] | Random one-variance perturbation weight norm | Can fail the weight bound; does not exercise every term of the full aggregate/dropout/training claim. |
| identities[10] | One chi-squared coefficient calculation | Arithmetic diagnostic, not a measured asymptotic loss floor. |
| identities[11] | Quadratic excess-risk identity on random coefficients | Useful algebra check; same assumed risk model on both sides. |
| identities[12] | L1 bound over random cases | Can find violations but cannot prove every pi/variance edge case. |
| coverage[1a] | Gaussian MC static floor | Can fail formula but the Gaussian model is built into simulation. Prior mu~N(0,1000²) is not literally flat; cancellation avoids testing prior scope. |
| coverage[1b] | Gaussian renormalized-coverage MSE plus2000 closed-form inequality cases | Can test its static covariance formula and sum normalized weights squared>=1/n; deliberately avoids every case degenerating to n=1. Does not test adaptive trajectory information. |
| coverage[1c] | One hand-selected noisier estimator | A selected comparator cannot establish a lower bound over all rules. |
| coverage[2a] | Rank3 latent source with6-dimensional top | Top observations fully identify latent offsets, so oracle residual near 1e-17 is degenerate; excellent relative figures do not establish generic predictability. |
| coverage[2b] | 200 perturbed linear maps | Can find a better tested linear map if formula wrong; no search over nonlinear/history rules. |
| coverage[2c] | Finite sample ridge curves under the synthetic covariance | Descriptive simulation; not a formal finite-n guarantee for real gradients. |
| coverage[3] | EMA noise plus a fixed floor added by construction | Tests the crossover of that imposed bias–variance model; PASS tests switch sign, not every displayed relative error. |
| coverage[4a] | Stationary heavy-ball simulation | Useful Gaussian/quadratic variance check;3% tolerance, not a general training theorem. |
| coverage[4b] | Tests corrected monotonic increase and bound at fixed effective step | The earlier vacuous wording test is fixed; this remains a scalar stationary calculation. |
| coverage[4c] | Same-curvature stationary bias/noise crossover | Useful proxy test; shared modeling assumptions, not LoRA cost or transient training. |
| coverage[5a] | Gaussian regression MC with5% tolerance | Finite test cases avoid actual interpolation n=r-1,r,r+1; infinite branch is automatically accepted. Heavy tails make Monte Carlo near the peak delicate. |
| coverage[5b] | Two algebraically equivalent scalar inequalities | Tautological threshold check; skipped n<r+2 cases still inflate the nominal case count. Does not test an empirical ridge cross-validation guard. |
| coverage[6] | Three chosen finite-feature predictor families | The oracle row is accepted unconditionally; tested estimators only need MC>=.99floor. No test of every measurable rule, intermediate observed blocks, unknown means or adaptive histories. |

| coverage[1d] | Skewed-offset nonlinear mean estimator | Correctly demonstrates the need for the Gaussian mean-floor restriction; independent exact .0425 vs .05 calculation retained. |
| coverage[7] | Linear maps from six Gaussian tilt coordinates to six rounds of reports; SVD conditional risk | Useful algebraic observability test including trajectory leakage. It builds linear tilts/exogenous noiseless gradients into the simulator and therefore does not test arbitrary minibatch-noise independence or GPT-2 separability. |

The near-zero-rank oracle, unconditionally accepted oracle/inf rows and algebraically equivalent guard inequalities remain limited tests. The positive-noise-only interpolation exception is missed. All these checks have CORRECT-BUT-IMPRECISE scope as finite tests; their use as universal empirical verification is UNSUPPORTED. Independent scripts cover non-isotropic and singular covariance, non-Gaussian offsets, adaptive history leakage, a changing separable variance, missing intermediate observations, mean-estimation covariance, a noiseless interpolation case, unequal weights and crash-adjusted compute.

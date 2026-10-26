"""Independent adversarial checks for Theorem 7.1; Python standard library only.

Run: python AUDIT/scripts/coverage_floor_counterexample.py
No repository modules are imported and no files are modified by this script.
The exact calculations, rather than the simulation tolerance, establish the result.
"""

import json
import math
import random
from fractions import Fraction


def moments(values):
    count = 0
    mean = 0.0
    m2 = 0.0
    for value in values:
        count += 1
        delta = value - mean
        mean += delta / count
        m2 += delta * (value - mean)
    return {"draws": count, "mse": mean,
            "mc_standard_error": math.sqrt(m2 / (count - 1) / count)}


def exponential_errors(rng, draws, mu, n):
    weight = 1.0 / (n + 1)
    for _ in range(draws):
        observed = [mu + rng.expovariate(1.0) - 1.0 for _ in range(n)]
        missing = mu + rng.expovariate(1.0) - 1.0
        mu_hat = min(observed) + 1.0 - 1.0 / n
        prediction = weight * (sum(observed) + mu_hat)
        target = weight * (sum(observed) + missing)
        yield (prediction - target) ** 2


def gaussian_errors(rng, draws, n):
    weight = 1.0 / (n + 1)
    for _ in range(draws):
        # At the fixed parameter value mu=0, predict the missing gradient by zero.
        observed = [rng.gauss(0.0, 1.0) for _ in range(n)]
        missing = rng.gauss(0.0, 1.0)
        prediction = weight * sum(observed)
        target = weight * (sum(observed) + missing)
        yield (prediction - target) ** 2


def main():
    n = 4
    weight = Fraction(1, n + 1)
    claimed = weight**2 * (1 + Fraction(1, n))
    exponential_risk = weight**2 * (1 + Fraction(1, n**2))
    pointwise_gaussian_risk = weight**2
    assert exponential_risk < claimed
    assert pointwise_gaussian_risk < claimed
    assert Fraction(1, 1)**2 * (1 + Fraction(1, 1**2)) == 2  # n=1 ties
    # Same known contributions cancel for arbitrary nonnegative target weights.
    out_weights = [Fraction(1, 10), Fraction(3, 10)]
    out_mass = sum(out_weights)
    missing_variance = sum(p*p for p in out_weights)
    nonuniform_claimed = missing_variance + out_mass**2 / n
    nonuniform_actual = missing_variance + out_mass**2 / n**2
    assert nonuniform_actual < nonuniform_claimed

    draws = 300_000
    result = {
        "seed": 20261025,
        "n_covering": n,
        "K": n + 1,
        "pi": "uniform 1/5",
        "offset_variance": 1,
        "claimed_floor_exact": str(claimed),
        "claimed_floor": float(claimed),
        "exponential_risk_exact": str(exponential_risk),
        "exponential_risk": float(exponential_risk),
        "relative_violation": float((claimed - exponential_risk) / claimed),
        "exponential_mc_mu_3": moments(exponential_errors(
            random.Random(20261025), draws, 3.0, n)),
        "gaussian_pointwise_risk_exact": str(pointwise_gaussian_risk),
        "gaussian_pointwise_mc_mu_0": moments(gaussian_errors(
            random.Random(20261026), draws, n)),
        "nonuniform_two_missing_claimed": str(nonuniform_claimed),
        "nonuniform_two_missing_actual": str(nonuniform_actual),
        "n_1_edge_case": "equal, as expected",
        "out_empty_edge_case": "observed target is exact; both risks zero",
        "conclusion": "The stated moment-only any-estimator bound is false. "
                      "The Gaussian conditional posterior-risk version survives."
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

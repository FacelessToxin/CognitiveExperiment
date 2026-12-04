"""Numerical checks for the reference sampler and convergence diagnostics."""
from pathlib import Path
import sys

import numpy as np
from scipy import integrate, special

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import assumption_checks as checks

# An intercept-only binomial posterior has one-dimensional quadrature ground truth.
X = np.ones((17, 1))
y = np.r_[np.ones(12), np.zeros(5)]

def density(beta):
    return np.exp(12 * beta - 17 * np.logaddexp(0., beta) - beta ** 2 / 8)

normalizer = integrate.quad(density, -12, 12, epsabs=1e-12)[0]
mean = integrate.quad(lambda b: b * density(b), -12, 12, epsabs=1e-12)[0] / normalizer
variance = integrate.quad(lambda b: (b - mean) ** 2 * density(b), -12, 12, epsabs=1e-12)[0] / normalizer
draws = checks.sample_logistic_intercepts(X, y, chains=4, warmup=500, draws=2500, seed=1903)
sample = draws['beta'].ravel()
assert abs(sample.mean() - mean) < .035, (sample.mean(), mean)
assert abs(sample.var() - variance) / variance < .08, (sample.var(), variance)
diagnostic = checks.chain_diagnostics(draws['beta'], ['Intercept']).iloc[0]
assert diagnostic.Rhat < 1.02 and diagnostic.bulk_ESS > 500, diagnostic

# Prior-only response-free design with a single group: beta and group effects
# should retain the specified independent Gaussian priors. This exercises the
# likelihood-preserving translation step, not just the scalar sampler.
rng = np.random.default_rng(42)
beta = 0.
effect = 0.
samples = []
for i in range(12000):
    # Independent prior-preserving elliptical transitions with constant likelihood.
    beta = checks._ellipse(np.array([beta]), 2., lambda proposal: 0., rng)[0]
    effect = checks._ellipse(np.array([effect]), .7, lambda proposal: 0., rng)[0]
    # Exact conditional translation for invariant eta = beta + effect.
    precision = 1 / 4 + 1 / .7 ** 2
    shift = rng.normal((effect / .7 ** 2 - beta / 4) / precision, 1 / np.sqrt(precision))
    original_eta = beta + effect
    beta += shift
    effect -= shift
    assert np.isclose(beta + effect, original_eta)
    if i >= 1000:
        samples.append((beta, effect))
samples = np.asarray(samples)
assert abs(samples[:, 0].var() / 4 - 1) < .08
assert abs(samples[:, 1].var() / .49 - 1) < .08
assert abs(np.corrcoef(samples.T)[0, 1]) < .06

# iid chains should mix, while a chain shifted by four SDs must be flagged.
normal = rng.normal(size=(4, 2000, 1))
good = checks.chain_diagnostics(normal, ['normal']).iloc[0]
normal[0] += 4
bad = checks.chain_diagnostics(normal, ['shifted']).iloc[0]
assert good.Rhat < 1.01 and good.bulk_ESS > 5000
assert bad.Rhat > 1.1 and bad.bulk_ESS < 100

# Slice updates target the log-scale prior when there are no random effects.
value, scalar = 0., []
for i in range(7000):
    value = checks._slice(value, lambda z: -.5 * (z / .5) ** 2, rng)
    if i >= 1000:
        scalar.append(value)
assert abs(np.mean(scalar)) < .025 and abs(np.var(scalar) / .25 - 1) < .08

# End-to-end random-intercept validation against two-dimensional quadrature.
# For one group eta = beta + b has variance 4 + sigma^2. Conditional Gaussian
# identities give beta moments without integrating beta and b separately.
def random_intercept_moments(order):
    nodes, weights = special.roots_hermitenorm(order)
    log_sd = .5 * nodes
    sigma2 = np.exp(2 * log_sd)
    total_variance = 4 + sigma2
    eta = nodes[:, None] * np.sqrt(total_variance)[None, :]
    likelihood = np.exp(12 * eta - 17 * np.logaddexp(0., eta))
    posterior_weight = likelihood * weights[:, None] * weights[None, :] / (2*np.pi)
    posterior_weight /= posterior_weight.sum()
    beta_mean = 4 / total_variance[None, :] * eta
    beta_variance = 4 * sigma2[None, :] / total_variance[None, :]
    first = np.sum(posterior_weight * beta_mean)
    second = np.sum(posterior_weight * (beta_variance + beta_mean**2))
    return np.array([first, second-first**2, np.sum(posterior_weight*log_sd[None, :])])

target = random_intercept_moments(240)
assert np.max(abs(target-random_intercept_moments(180))) < .004
mixed = checks.sample_logistic_intercepts(X, y, groups=[np.zeros(len(y), dtype=int)],
    chains=4, warmup=750, draws=3000, seed=2010)
beta_draw = mixed['beta'].ravel()
observed = np.array([beta_draw.mean(), beta_draw.var(), mixed['log_sd'].mean()])
assert abs(observed[0]-target[0]) < .06, (observed, target)
assert abs(observed[1]-target[1])/target[1] < .1, (observed, target)
assert abs(observed[2]-target[2]) < .04, (observed, target)
print('Passed: posterior versus quadrature, Gaussian translation invariance/prior moments,')
print('rank-normalized chain diagnostics, log-scale slice prior moments, and full random-intercept posterior.')

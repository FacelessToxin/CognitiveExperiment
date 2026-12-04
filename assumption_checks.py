"""Sampling and chain diagnostics used by notebooks/assumptions.ipynb.

All plots, tests, model specifications and interpretations live in the notebook.
This module isolates the reusable sampler so its numerical checks can run alone.
No input data or existing analysis results are changed.
"""

import time

import numpy as np
import pandas as pd
from scipy import linalg, special, stats


def _ellipse(current, prior_sd, log_likelihood, rng):
    """Elliptical slice update for a zero-mean isotropic Gaussian prior."""
    direction = rng.normal(size=current.shape) * prior_sd
    threshold = log_likelihood(current) + np.log(rng.uniform())
    angle = rng.uniform(0, 2 * np.pi)
    left, right = angle - 2 * np.pi, angle
    for _ in range(10000):
        proposal = current * np.cos(angle) + direction * np.sin(angle)
        if log_likelihood(proposal) >= threshold:
            return proposal
        if angle < 0:
            left = angle
        else:
            right = angle
        angle = rng.uniform(left, right)
    raise RuntimeError("Elliptical slice bracket failed to find an acceptable draw.")


def _slice(current, log_density, rng, width=.8):
    """Univariate slice sampling with stepping out and bracket shrinkage."""
    threshold = log_density(current) + np.log(rng.uniform())
    left = current - rng.uniform() * width
    right = left + width
    # Expand completely rather than truncate a still-open slice.
    for _ in range(10000):
        if log_density(left) <= threshold:
            break
        left -= width
    else:
        raise RuntimeError("Left slice bracket did not close.")
    for _ in range(10000):
        if log_density(right) <= threshold:
            break
        right += width
    else:
        raise RuntimeError("Right slice bracket did not close.")
    for _ in range(10000):
        proposal = rng.uniform(left, right)
        if log_density(proposal) >= threshold:
            return proposal
        if proposal < current:
            left = proposal
        else:
            right = proposal
    raise RuntimeError("Slice bracket failed to find an acceptable draw.")


def _group_slice(current, index, offset, y, prior_sd, rng, width=1.):
    """Simultaneous scalar slice transitions for conditionally independent intercepts.

    Each group's likelihood depends only on its own coefficient conditional on
    all other model terms. Vectorisation changes computation, not the scalar
    stepping-out/shrinkage transition used for each independent conditional.
    """
    def density(value):
        eta = offset + value[index]
        return (np.bincount(index, weights=y * eta - np.logaddexp(0., eta), minlength=len(value))
                - .5 * (value / prior_sd) ** 2)

    threshold = density(current) + np.log(rng.uniform(size=len(current)))
    left = current - width * rng.uniform(size=len(current))
    right = left + width
    for boundary, direction in [(left, -1), (right, 1)]:
        for _ in range(10000):
            expand = density(boundary) > threshold
            if not expand.any():
                break
            boundary[expand] += direction * width
        else:
            raise RuntimeError("Group slice bracket did not close.")
    output = current.copy()
    active = np.ones(len(current), dtype=bool)
    for _ in range(10000):
        proposal = rng.uniform(left, right)
        accept = active & (density(proposal) >= threshold)
        output[accept] = proposal[accept]
        active[accept] = False
        if not active.any():
            return output
        below = active & (proposal < current)
        above = active & ~below
        left[below] = proposal[below]
        right[above] = proposal[above]
    raise RuntimeError("Group slice bracket failed to find acceptable draws.")


def sample_logistic_intercepts(X, y, groups=(), *, fe_prior=2., sd_prior=.5,
                               chains=4, warmup=1000, draws=2500, seed=20261204,
                               initial=None, random_df=None):
    """MCMC for the same priors/likelihood as statsmodels' intercept-only GLMM.

    beta ~ Normal(0, fe_prior); log(sigma_g) ~ Normal(0, sd_prior);
    b_g ~ Normal(0, sigma_g); y ~ Bernoulli(expit(X beta + sum(b_g[index]))).

    Fixed coefficients use elliptical slice sampling (Murray et al., 2010).
    Independent group intercept conditionals use simultaneous scalar slice
    updates; log SDs use centred/noncentred scalar slice updates. Gaussian translation updates along
    likelihood-preserving directions improve mixing where fixed effects and
    group intercepts overlap. They do not change the target distribution.
    groups must contain contiguous zero-based integer index arrays. random_df
    optionally replaces Gaussian effects with Student-t scale-mixture effects;
    sigma is then a t scale, not its standard deviation.
    """
    X, y = np.asarray(X, float), np.asarray(y, float)
    groups = [np.asarray(index, int) for index in groups]
    if X.ndim != 2 or y.shape != (len(X),) or not np.isin(y, [0, 1]).all():
        raise ValueError("Expected a finite design matrix and a binary response vector.")
    if not np.isfinite(X).all() or fe_prior <= 0 or sd_prior <= 0:
        raise ValueError("Design and prior scales must be valid.")
    sizes, translations = [], []
    for index in groups:
        size = int(index.max()) + 1
        if index.shape != y.shape or not np.array_equal(np.unique(index), np.arange(size)):
            raise ValueError("Group indices must be complete, contiguous and zero-based.")
        sizes.append(size)
        first = np.array([np.flatnonzero(index == j)[0] for j in range(size)])
        gx = X[first]
        columns = np.flatnonzero(np.all(np.isclose(X, gx[index]), axis=0))
        translations.append((columns, gx[:, columns]))
    k = X.shape[1]
    output = {"beta": np.empty((chains, draws, k)),
              "log_sd": np.empty((chains, draws, len(groups))),
              "effects": [np.empty((chains, draws, size)) for size in sizes]}
    started = time.perf_counter()
    for chain, child in enumerate(np.random.SeedSequence(seed).spawn(chains)):
        rng = np.random.default_rng(child)
        beta = np.zeros(k) if initial is None else np.array(initial["beta"], float)
        log_sd = np.zeros(len(groups)) if initial is None else np.array(initial["log_sd"], float)
        effects = [np.zeros(size) for size in sizes] if initial is None else [
            np.array(x, float) for x in initial["effects"]]
        beta += rng.normal(0, .3, k)
        log_sd += rng.normal(0, .2, len(groups))
        effects = [b + rng.normal(0, .2, len(b)) for b in effects]
        local_precision = [np.ones(size) for size in sizes]

        def likelihood(eta):
            return np.sum(y * eta - np.logaddexp(0., eta))

        for iteration in range(warmup + draws):
            random_eta = sum((b[index] for b, index in zip(effects, groups)), np.zeros(len(y)))
            beta = _ellipse(beta, fe_prior, lambda proposal: likelihood(X @ proposal + random_eta), rng)
            eta = X @ beta + random_eta
            for g, index in enumerate(groups):
                offset = eta - effects[g][index]
                effects[g] = _group_slice(effects[g], index, offset, y,
                    np.exp(log_sd[g]) / np.sqrt(local_precision[g]), rng)
                eta = offset + effects[g][index]
                if random_df is not None:
                    local_precision[g] = rng.gamma(
                        (random_df + 1) / 2,
                        2 / (random_df + effects[g] ** 2 * np.exp(-2 * log_sd[g])))
                squares = float((effects[g] ** 2 * local_precision[g]).sum())

                def log_scale(value):
                    with np.errstate(over="ignore"):
                        return -sizes[g] * value - .5 * squares * np.exp(-2 * value) - .5 * (value / sd_prior) ** 2

                log_sd[g] = _slice(log_sd[g], log_scale, rng)
                columns, gx = translations[g]
                if len(columns):
                    inverse_variance = np.exp(-2 * log_sd[g]) * local_precision[g]
                    precision = np.eye(len(columns)) / fe_prior ** 2 + gx.T @ (inverse_variance[:, None] * gx)
                    factor = linalg.cho_factor(precision, lower=True, check_finite=False)
                    linear = gx.T @ (inverse_variance * effects[g]) - beta[columns] / fe_prior ** 2
                    mean = linalg.cho_solve(factor, linear, check_finite=False)
                    shift = mean + linalg.solve_triangular(
                        factor[0].T, rng.normal(size=len(columns)), lower=False, check_finite=False)
                    beta[columns] += shift
                    effects[g] -= gx @ shift
                    # The translation preserves eta exactly.
                # Interweave a noncentred scale update: hold z = b/sigma fixed.
                # Its Gaussian (or conditional t-mixture) prior is independent of
                # sigma, so only likelihood + log-SD prior enter this slice.
                standardized = effects[g] * np.exp(-log_sd[g])
                offset = eta - effects[g][index]

                def noncentred_scale(value):
                    with np.errstate(over="ignore", invalid="ignore"):
                        proposal_eta = offset + np.exp(value) * standardized[index]
                        density = likelihood(proposal_eta) - .5 * (value / sd_prior) ** 2
                    return density if np.isfinite(density) else -np.inf

                log_sd[g] = _slice(log_sd[g], noncentred_scale, rng, width=.5)
                effects[g] = standardized * np.exp(log_sd[g])
                eta = offset + effects[g][index]
            if iteration >= warmup:
                j = iteration - warmup
                output["beta"][chain, j] = beta
                output["log_sd"][chain, j] = log_sd
                for g in range(len(groups)):
                    output["effects"][g][chain, j] = effects[g]
    output["seconds"] = time.perf_counter() - started
    return output


def sample_model(result, **kwargs):
    """Extract categorical random-intercept indices and priors from a fitted GLMM."""
    model = result.model
    Z = model.exog_vc.toarray()
    indices, starts = [], []
    for group in range(model.k_vcp):
        columns = np.flatnonzero(model.ident == group)
        block = Z[:, columns]
        if not (np.isin(block, [0, 1]).all() and np.all(block.sum(axis=1) == 1)):
            raise ValueError("The reference sampler supports random intercepts, not slope designs.")
        indices.append(block.argmax(axis=1))
        starts.append(result.vc_mean[columns])
    return sample_logistic_intercepts(
        model.exog, model.endog, indices, fe_prior=model.fe_p, sd_prior=model.vcp_p,
        initial={"beta": result.fe_mean, "log_sd": result.vcp_mean, "effects": starts}, **kwargs)


def _split(x):
    half = x.shape[1] // 2
    return np.concatenate([x[:, :half], x[:, -half:]], axis=0)


def _rank_normal(x):
    ranks = stats.rankdata(x.ravel(), method="average").reshape(x.shape)
    return special.ndtri((ranks - .375) / (x.size + .25))


def _rhat(x):
    n = x.shape[1]
    within = np.var(x, axis=1, ddof=1).mean()
    between = n * np.var(x.mean(axis=1), ddof=1)
    return np.sqrt(((n - 1) * within / n + between / n) / within) if within > 0 else np.inf


def _ess(x):
    """Split-chain ESS with between-chain variance and initial positive/monotone pairs."""
    m, n = x.shape
    centered = x - x.mean(axis=1, keepdims=True)
    fft = np.fft.rfft(centered, n=2 * n, axis=1)
    autocov = np.fft.irfft(fft * fft.conjugate(), n=2 * n, axis=1)[:, :n] / n
    within = autocov[:, 0].mean() * n / (n - 1)
    var_plus = (n - 1) / n * within + np.var(x.mean(axis=1), ddof=1)
    if var_plus <= 0:
        return np.nan
    rho = 1 - (within - autocov.mean(axis=0)) / var_plus
    rho[0] = 1
    pairs = []
    for j in range(0, n - 1, 2):
        pair = rho[j] + rho[j + 1]
        if pair < 0:
            break
        pairs.append(min(pair, pairs[-1]) if pairs else pair)
    tau = max(-1 + 2 * sum(pairs), 1 / np.log10(max(m * n, 10)))
    return min(m * n / tau, m * n)


def chain_diagnostics(draws, names):
    """Rank/folded split R-hat, bulk ESS and 5/95% tail ESS (Vehtari et al.)."""
    draws = np.asarray(draws, float)
    if draws.ndim != 3 or draws.shape[0] < 2 or draws.shape[1] < 20:
        raise ValueError("Expected multiple chains with at least 20 retained draws.")
    rows = []
    for j, name in enumerate(names):
        x = _split(draws[:, :, j])
        rank = _rank_normal(x)
        folded = _rank_normal(np.abs(x - np.median(x)))
        low, high = np.quantile(x, [.05, .95])
        rows.append({"parameter": name, "Rhat": max(_rhat(rank), _rhat(folded)),
                     "bulk_ESS": _ess(rank),
                     "tail_ESS": min(_ess((x <= low).astype(float)), _ess((x <= high).astype(float)))})
    return pd.DataFrame(rows)

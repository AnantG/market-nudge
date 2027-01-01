"""
split_check.py

Checks how each cause splits the correction between the wait and the report
(Section 5 of MATH.md). Everything is simulated, so there's no market data in here.

    python3 scripts/split_check.py

A price wobbles during the wait, then jumps to 0 or 1 when the report comes out.
L is the total amount of news that arrives during the wait.
"""
import numpy as np
from scipy.integrate import quad

def win_prob(p, s):
    """Exact chance of a yes at price p under longshot chasing (MATH.md, Section 4)."""
    f = lambda z: np.exp(2 * s * z * (1 - z))
    return quad(f, 0, p)[0] / quad(f, 0, 1)[0]

def wait(p0, s, L, markets, rng, n=2000):
    """Prices at the end of the wait. Each step is a binomial draw (the discrete
    Wright-Fisher chain), so a price can never leave [0, 1]."""
    p = np.full(markets, float(p0))
    for _ in range(round(L * n)):
        p = rng.binomial(n, np.clip(p + s * p * (1 - p) * (2 * p - 1) / n, 0, 1)) / n
    return p

rng = np.random.default_rng(2026)

# ---------------------------- a fair market: how fast does each shape fade?
p0, L = 0.20, 0.30
p = wait(p0, 0, L, 200_000, rng)
for name, f, k in (("p(1-p)        disagreement    ", lambda x: x * (1 - x), 1),
                   ("p(1-p)(1-2p)  longshot chasing", lambda x: x * (1 - x) * (1 - 2 * x), 3)):
    print(f"left at the report, {name}  simulated {f(p).mean() / f(p0):.3f}"
          f"   formula exp(-{k}L) = {np.exp(-k * L):.3f}")

# ---------------------------- strong longshot chasing, where "small" stops being small
p0, s, L = 0.20, 3.0, 0.09
p = wait(p0, s, L, 400_000, rng)
total = p0 - win_prob(p0, s)
print(f"\nlongshot chasing with s = {s:.0f}, L = {L}:  share fixed before the report"
      f"  simulated {(p0 - p.mean()) / total:.0%}   first-order formula {1 - np.exp(-3 * L):.0%}")

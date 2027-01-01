"""
theory_checks.py

Simulation checks and figures for "Measuring the Nudge".
There is NO market data in here. Everything is simulated from the model, so
this only tests the math and the estimator, not the real world.

Run:  python3 scripts/theory_checks.py
Out:  figures/fig1..fig4, plus the numbers in the last table of MATH.md
"""
import os
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm",
                     "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "legend.frameon": False})
BLUE, ORANGE, GREEN, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#52514e"

# ---------------------------------------------------------------- formulas
def win_prob(p, s):
    """Exact P(yes | price p) under the longshot model (MATH.md, Section 4)."""
    f = lambda z: np.exp(2 * s * z * (1 - z))
    return quad(f, 0, p)[0] / quad(f, 0, 1)[0]

def m_lock(p, tau, r):      # mispricing from locked-up money (first order)
    return 0.5 * r * tau * (1 - 2 * p)

def m_long(p, s):           # mispricing from longshot chasing (first order)
    return s / 3 * p * (1 - p) * (1 - 2 * p)

def info_path(p):           # information about s in one full price path
    return (1 - (2 * p - 1) ** 4) / 24

def info_outcome(p):        # information about s in one (price, outcome) pair
    return p * (1 - p) * (2 * p - 1) ** 2 / 9

# --------------------------------------------------------------- simulation
def simulate(p0, s, markets, rng, n=400, U=16, keep=False):
    """
    Step the price in information time u, with du = 1/n.

    A plain Euler step can jump past 0 or 1, and clipping it back adds a fake
    drift at the edges. So I use the discrete Wright-Fisher chain instead,
    where each new price is a binomial draw. Its mean and variance are exact
    and it can never leave [0, 1].
    """
    p = np.full(markets, float(p0))
    num, den = np.zeros(markets), np.zeros(markets)
    t_abs = np.full(markets, np.nan)
    path = [p.copy()]
    du = 1 / n
    for i in range(int(U * n)):
        v = p * (1 - p)
        q = rng.binomial(n, np.clip(p + s * v * (2 * p - 1) * du, 0, 1)) / n
        num += (2 * p - 1) * (q - p)                # top of s-hat, Section 6
        den += v * (2 * p - 1) ** 2 * du            # bottom of s-hat
        new = np.isnan(t_abs) & ((q == 0) | (q == 1))
        t_abs[new] = (i + 1) * du
        p = q
        if keep:
            path.append(p.copy())
    return dict(end=p, num=num, den=den, t_abs=t_abs, path=np.array(path))

rng = np.random.default_rng(2026)

# ----------------------------------------------------- numbers for MATH.md
print("p0    s   win(sim) win(exact) | s_hat   se   | info(sim) info(formula, s=0)"
      " | T_abs(sim) 2H (s=0)")
for p0 in (0.05, 0.20, 0.50):
    for s in (0.0, 1.0):
        o = simulate(p0, s, 40000, rng)
        H2 = -2 * (p0 * np.log(p0) + (1 - p0) * np.log(1 - p0))
        print(f"{p0:.2f} {s:.1f}  {o['end'].mean():.4f}   {win_prob(p0, s):.4f}"
              f"    | {o['num'].sum()/o['den'].sum():+.3f}"
              f"  {1/np.sqrt(o['den'].sum()):.3f} | {o['den'].mean():.4f}"
              f"    {info_path(p0):.4f}          | {np.nanmean(o['t_abs']):.3f}      {H2:.3f}")
s_star = brentq(lambda s: win_prob(0.05, s) - 0.02, 0, 20)
print(f"s that makes a 5-cent contract win 2% of the time: {s_star:.2f}")

# ------------------------------------------------------- Fig 1: fair market
o = simulate(0.5, 0.0, 6, np.random.default_rng(11), n=2000, U=6, keep=True)
u = np.arange(o["path"].shape[0]) / 2000
life = 1 - np.exp(-u)                       # fraction of the market's life used
fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.7))
g = np.linspace(0, 1, 300)
ax[0].plot(g, np.sqrt(g * (1 - g)), color=BLUE, lw=2)
ax[0].set(xlabel="price $p$", ylabel=r"wobble size $\sqrt{p(1-p)}$",
          title="(a) the wobble dies at the edges")
for k in range(6):
    ax[1].plot(life, o["path"][:, k], color=BLUE, lw=0.9, alpha=0.75)
ax[1].set(xlabel="fraction of market life used, $t/T$", ylabel="price $p$",
          ylim=(-0.02, 1.02), title="(b) six simulated fair markets")
fig.tight_layout(); fig.savefig(f"{OUT}/fig1_fair_market.png", dpi=200); plt.close(fig)

# ---------------------------------------------- Fig 2: calibration curves
fig, ax = plt.subplots(figsize=(4.3, 3.7))
ax.plot([0, 1], [0, 1], color=GREY, lw=1, ls="--", label="fair market, $s=0$")
for s, c, mk in ((1.0, BLUE, "o"), (3.0, ORANGE, "s")):
    ax.plot(g, [win_prob(z, s) for z in g], color=c, lw=2, label=f"exact, $s={s:.0f}$")
    pts = np.arange(0.1, 0.95, 0.1)
    ax.plot(pts, [simulate(z, s, 8000, rng)["end"].mean() for z in pts], mk,
            color=c, ms=6, mec="white", mew=0.8, label=f"simulated, $s={s:.0f}$")
ax.set(xlabel="price $p$", ylabel="chance the market resolves yes",
       xlim=(0, 1), ylim=(0, 1))
ax.legend(fontsize=8.5, loc="upper left")
fig.tight_layout(); fig.savefig(f"{OUT}/fig2_calibration.png", dpi=200); plt.close(fig)

# ------------------------------------------------- Fig 3: the fingerprints
r, s = 0.04, 1.0
fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.9))
for d, ls in ((365, "-"), (180, "--"), (30, ":")):
    ax[0].plot(g, 100 * m_lock(g, d / 365, r), color=BLUE, lw=2, ls=ls,
               label=f"locked-up money, {d} days left")
ax[0].plot(g, 100 * m_long(g, s), color=ORANGE, lw=2, label="longshot chasing, any time")
ax[0].axhline(0, color=GREY, lw=0.8)
ax[0].set(xlabel="price $p$", ylabel="mispricing $m$ (cents)", ylim=(-4.4, 7.6),
          title="(a) shape across prices")
ax[0].legend(fontsize=7.3, loc="upper right")
days = np.linspace(0, 365, 200)
ax[1].plot(days, 100 * m_lock(0.05, days / 365, r), color=BLUE, lw=2, label="locked-up money")
ax[1].plot(days, np.full_like(days, 100 * m_long(0.05, s)), color=ORANGE, lw=2,
           label="longshot chasing")
ax[1].invert_xaxis()
ax[1].set(xlabel="days left until the deadline", ylabel="mispricing at 5 cents (cents)",
          ylim=(0, 2.6), title="(b) a 5-cent contract over time")
ax[1].legend(fontsize=8, loc="upper right")
fig.tight_layout(); fig.savefig(f"{OUT}/fig3_fingerprints.png", dpi=200); plt.close(fig)

# ---------------------------------------------------- Fig 4: how much data
fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.8))
ax[0].plot(g, info_path(g), color=BLUE, lw=2, label="whole price path")
ax[0].plot(g, info_outcome(g), color=ORANGE, lw=2, label="one price and the outcome")
ax[0].set(xlabel="starting price $p_0$", ylabel="information about $s$ per market",
          ylim=(0, 0.058), title="(a) a path beats an outcome")
ax[0].legend(fontsize=8, loc="upper center")
N, true_s = 1500, 0.4
est = []
for _ in range(300):                        # 300 fake studies of 1500 markets
    o = simulate(0.5, true_s, N, rng, n=100, U=12)
    est.append(o["num"].sum() / o["den"].sum())
est = np.array(est)
ax[1].hist(est, bins=22, color=BLUE, edgecolor="white", lw=0.8)
ax[1].axvline(true_s, color=GREY, lw=1.5, ls="--")
ax[1].text(true_s + 0.012, ax[1].get_ylim()[1] * 1.02, "true $s=0.4$", fontsize=8.5)
ax[1].set(xlabel=r"estimate $\hat{s}$", ylabel="number of simulated studies",
          title="(b) 300 studies of 1500")
ax[1].set_ylim(0, ax[1].get_ylim()[1] * 1.12)
fig.tight_layout(); fig.savefig(f"{OUT}/fig4_information.png", dpi=200); plt.close(fig)
print(f"300 studies of {N}: mean {est.mean():.3f}, sd {est.std():.3f}, "
      f"predicted sd {np.sqrt(24/N):.3f}")

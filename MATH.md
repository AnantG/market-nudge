# The Math

This is the theory behind [Measuring the Nudge](README.md). There's no market data in it. Prices run from 0 to 1, so 0.30 means 30 cents.

## 1. A fair market

Let $Y$ be 1 if the event happens and 0 if it doesn't. A fair price is the best guess of $Y$ given everything known so far,

```math
p_t = \mathbb{E}[\,Y \mid \mathcal{F}_t\,].
```

Today's best guess already contains today's best guess of tomorrow's guess, so a fair price has no drift. It still moves when news arrives, a lot near 50 cents and barely at all near the ends. The simplest wobble that does this is

```math
dp = \sqrt{\lambda(t)\,p(1-p)}\;dW_t ,
```

where $\lambda(t)$ sets how fast news comes in. Being fair only forces the drift to be zero. The $p(1-p)$ shape is an extra assumption. [Xi et al. (2026)](https://arxiv.org/abs/2607.08199) tested this fair version on real markets before me. It's also the neutral Wright-Fisher diffusion from genetics, which describes how common a gene is as it drifts through a population.

## 2. Adding the nudge

Now let the market be slightly unfair:

```math
dp = \mu(p,t)\,dt + \sqrt{\lambda(t)\,p(1-p)}\;dW_t .
```

Let $q(p,t)$ be the true chance of winning at price $p$, and call the mispricing $m = p - q$. Overpriced longshots mean $m>0$ below 50 cents.

The true chance satisfies the backward equation

```math
\partial_t q + \mu\,\partial_p q + \tfrac12\lambda\,p(1-p)\,\partial_p^2 q = 0 .
```

Put in $q=p-m$ and drop the product of the two small quantities $\mu$ and $\partial_p m$. What's left is

```math
\boxed{\;\frac{\partial m}{\partial t} + \frac{\lambda(t)}{2}\,p(1-p)\,\frac{\partial^2 m}{\partial p^2} = \mu(p,t)\;}
```

This is the main tool. If you give me a cause, it tells me the drift, and if you give me a drift, it tells me how wrong the prices should be.

One thing is easy to get backwards. The bias squeezes prices *toward* 50 cents, but they have to end up at the truth, so on average they drift *away* from 50 cents as time goes on.

## 3. Where the nudge comes from

Take a rod-shaped protein in an electric field, and let $x=\cos\theta$ for the angle between the rod and the field. If the aligning energy is $`-\kappa\,k_BT\,x^2`$, then with $p=(1+x)/2$ the rod's orientation follows

```math
dp = \Big[\underbrace{D(1-2p)}_{\text{tumbling}} + \underbrace{4\kappa D\,p(1-p)(2p-1)}_{\text{field}}\Big]dt + \sqrt{2D\,p(1-p)}\;dW_t .
```

The wobble is exactly the one in the fair market. The tumbling term can't carry over, because in a market it'd be a drift you could trade on. The field term can. It vanishes at 0, 1/2 and 1, treats yes and no the same way, and pushes away from the middle.

## 4. Three causes

**A. Locked-up money.** Buying a yes and a no together costs a dollar and pays a dollar at the deadline, so that dollar earns nothing in the meantime. If traders could earn a rate $r$ somewhere else, the price can sit anywhere in a band around the true chance without anyone bothering to correct it. Assuming it sits mid-band, with $\tau$ the time left,

```math
\mu_A = r\,(p-\tfrac12), \qquad m_A \approx \frac{r\tau}{2}\,(1-2p).
```

**B. Longshot chasing.** People like cheap tickets with big payoffs. That has nothing to do with the calendar, so it runs along with the news. Using the field term with strength $s$,

```math
\mu_B = \lambda\,s\,p(1-p)(2p-1), \qquad m_B \approx \frac{s}{3}\,p(1-p)(1-2p).
```

Here the true chance can also be found exactly. This is Kimura's 1962 result for a gene with this kind of selection:

```math
q(p) = \frac{\int_0^p e^{2s z(1-z)}\,dz}{\int_0^1 e^{2s z(1-z)}\,dz}.
```

**C. Disagreement.** In Ottaviani and Sørensen (2015), traders start with different beliefs and limited money, so the price doesn't move as far as it should when news arrives. My version of their model, for small $c$, is

```math
\mu_C = \lambda\,c\,p(1-p), \qquad m_C \approx -c\,p(1-p),
```

where the sign of $c$ depends on which way the early news pushed.

![Mispricing from locked-up money and longshot chasing](figures/fig3_fingerprints.png)

*Mispricing for an interest rate of 4% a year and a longshot strength of 1. These values are only for illustration and aren't fitted to anything.*

## 5. The wait and the report

For a contract that waits on a scheduled report, the price wobbles during the wait and then jumps to 0 or 1 when the number comes out. The correction splits into

```math
\underbrace{\mathbb{E}[p_0-Y]}_{\text{total bias}} = \underbrace{\mathbb{E}[p_0-p_T]}_{\text{fixed before the report}} + \underbrace{\mathbb{E}[p_T-Y]}_{\text{fixed by the report}} .
```

That's only bookkeeping, and it's true for any market. The part that isn't obvious is how each cause divides the total.

Let $\Lambda$ be the total news that arrives during the wait, and let $`L=\tfrac12\,p(1-p)\,\partial_p^2`$ be the operator that carries averages forward in a fair market. Two of the shapes come back as multiples of themselves:

```math
L\big[p(1-p)\big] = -1\cdot p(1-p), \qquad L\big[p(1-p)(1-2p)\big] = -3\cdot p(1-p)(1-2p).
```

So each one fades at its own rate while the contract waits. $e^{-\Lambda}$ of the disagreement shape is left for the report, and $e^{-3\Lambda}$ of the longshot shape. Locked-up money has nothing left to wait for at the release, so $m_A$ goes to zero and all of it is corrected before.

| Cause | Fixed before the report | Fixed by the report |
|---|---|---|
| A. Locked-up money | $1$ | $0$ |
| B. Longshot chasing | $1-e^{-3\Lambda}$ | $e^{-3\Lambda}$ |
| C. Disagreement | $1-e^{-\Lambda}$ | $e^{-\Lambda}$ |

**Measuring** $\Lambda$. Comparing $p(1-p)$ at the start and at the end doesn't work well, because a drift away from 50 cents also makes $p(1-p)$ smaller, and the drift would get counted as news. Adding up the squared price changes is better, since a small drift barely changes it:

```math
1-e^{-\Lambda} = \frac{\mathbb{E}\big[\sum(\Delta p)^2\big]}{p_0(1-p_0)} .
```

## 6. Measuring the strength from a whole path

When news trickles in all the way to the deadline, following a price is worth more than checking it once against the outcome. Let $u$ be time measured in news, so $`du=\lambda\,dt`$. The best estimate of $s$ from a set of paths is

```math
\hat s = \frac{\sum\int (2p-1)\,dp}{\sum\int p(1-p)(2p-1)^2\,du} .
```

For small $s$, one market starting at $p_0$ carries the information

```math
I(p_0) = \frac{1-(2p_0-1)^4}{24} \le \frac{1}{24}, \qquad \mathrm{SE}(\hat s) \approx \frac{1}{\sqrt{N\,I(p_0)}} ,
```

so one market can never tell you more than 1/24, however often you sample its price. A single price and outcome carries $I_Y = p_0(1-p_0)(2p_0-1)^2/9$, and the ratio of the two is

```math
\frac{I}{I_Y} = \frac32\left[1+\frac{1}{(2p_0-1)^2}\right] \ge 3 .
```

A path is always worth at least three outcomes.

![Information in a path and in an outcome, and 300 simulated studies](figures/fig4_information.png)

## 7. Simulation against theory

Each row is 40,000 simulated markets. A normal time step can overshoot 0 or 1, and clipping it back adds a fake drift, so each new price is drawn from a binomial distribution and can't leave the interval.

| $p_0$ | $s$ | Wins, simulated | Wins, exact | Estimate of $s$ | Standard error |
|---|---|---|---|---|---|
| 0.05 | 0 | 0.0498 | 0.0500 | 0.005 | 0.042 |
| 0.05 | 1 | 0.0377 | 0.0372 | 1.010 | 0.046 |
| 0.20 | 0 | 0.1999 | 0.2000 | -0.005 | 0.026 |
| 0.20 | 1 | 0.1675 | 0.1693 | 0.975 | 0.028 |
| 0.50 | 0 | 0.4987 | 0.5000 | -0.039 | 0.024 |
| 0.50 | 1 | 0.5039 | 0.5000 | 0.977 | 0.026 |

## What the math assumes

- A fair price has no drift, which ignores any reward for taking risk.
- The nudge is small.
- Under locked-up money, the price sits in the middle of its band.
- Only one cause acts at a time. A real market could be a mix.

## References

- M. Kimura, "On the Probability of Fixation of Mutant Genes in a Population," *Genetics* 47(6), 1962.
- M. Ottaviani and P. N. Sørensen, "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects," *American Economic Review* 105(1), 2015.
- W. Xi, C. C. Moallemi, M. Pai and S. Wang, "Volatility in Prediction Markets: A Structural Approach," [arXiv:2607.08199](https://arxiv.org/abs/2607.08199), 2026.

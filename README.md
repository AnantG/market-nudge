# Measuring the Nudge: When Does the Longshot Bias Get Fixed?

On a prediction market, a contract that costs 10 cents should win about 10% of the time. Cheap contracts often win a little less than that, and expensive ones a little more. This is called the **favorite-longshot bias**. Every contract settles at $1 or nothing, so something has to fix a wrong price along the way, and this project asks when that happens.

It looks at contracts that wait for a scheduled economic report, like inflation, jobs or a Fed decision. Everyone knows the minute the number comes out, so a contract's life splits cleanly into the wait and the report.

**Research question:** Does the longshot bias get fixed gradually while people trade and wait, or all at once when the report comes out?

![Size of the price wobble, and six simulated markets](figures/fig1_fair_market.png)

*Simulated from the model. The price wobbles most near 50 cents, and it ends at 0 or 1.*

## Status

| Part | Status |
|---|---|
| Model and math | Done ([`MATH.md`](MATH.md)) |
| Checks on simulated markets | Done |
| Tests on real prices | First round done, not posted yet |
| Paper | Draft in progress |

**About the results:** I've run the first tests on prices from [Kalshi](https://kalshi.com). I'm holding the results, charts and data code back until I've confirmed that Kalshi's data terms let me publish them. Everything here comes from the math or from simulated markets.

This is independent research and hasn't been peer reviewed.

## The idea

A fair price is the best guess given everything known so far, so it shouldn't drift. It still wobbles when news comes in. Adding a small drift $\mu$, the "nudge", gives

```math
dp = \mu\,dt + \sqrt{\lambda\,p(1-p)}\;dW
```

and then a jump to 0 or 1 when the report comes out. I came to this from biophysics, where I modeled how a weak electric field nudges a protein that's being knocked around by water. The random motion is known, there's one small extra term, and the job is to find how big it is and where it comes from.

Let $p_0$ be the price some days out, $p_T$ the last price before the report and $Y$ the outcome. The correction splits into two parts:

```math
\underbrace{p_0 - Y}_{\text{total}} = \underbrace{(p_0 - p_T)}_{\text{before the report}} + \underbrace{(p_T - Y)}_{\text{by the report}}
```

Each explanation of the bias divides it differently. $\Lambda$ is how much news arrives during the wait, and the last column is an example, not a measurement.

| Cause | Share fixed before the report | If $\Lambda = 0.3$ |
|---|---|---|
| **Locked-up money:** your dollar earns nothing while you wait | $1$ | 100% |
| **Longshot chasing:** people overpay for cheap tickets | $1-e^{-3\Lambda}$ | 59% |
| **Disagreement:** traders start with different beliefs | $1-e^{-\Lambda}$ | 26% |

So measuring the split on real prices is a way to tell the causes apart.

## Checks on simulated markets

Before using a formula on real prices, I tested it on fake markets where I know the right answer.

- **The fading rates match.** In 200,000 simulated fair markets starting at 20 cents with $\Lambda=0.3$, the disagreement shape had 0.741 of its size left at the report and the longshot shape had 0.407. The formulas give 0.741 and 0.407.
- **The formulas are for small biases.** With strong longshot chasing, 27% of the bias was fixed before the report, against 24% from the formula.
- **The estimator works.** Across 300 simulated studies with a true strength of 0.4, the average estimate was 0.396.

<img src="figures/fig2_calibration.png" width="460" alt="How often a contract wins at each price under longshot chasing, formula and simulation">

*How often a contract wins under longshot chasing. Lines are the exact formula and markers are simulated markets.*

These checks show the math holds together if the model is right. They don't say whether real markets follow it.

## What's in this repository

| File | Contents |
|---|---|
| [`MATH.md`](MATH.md) | The full derivation |
| [`scripts/theory_checks.py`](scripts/theory_checks.py) | Simulation checks, and every figure here (about 2 to 3 minutes) |
| [`scripts/split_check.py`](scripts/split_check.py) | Checks the before and after split (about 20 seconds) |
| [`figures/`](figures/) | Theory figures |

## Run it

```bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
python3 scripts/split_check.py
python3 scripts/theory_checks.py
```

## Next steps

- Post the results once the data question is settled
- Repeat the test on new reports
- Finish the paper

## Author

Anant Grover

**AI use:** I used Claude, an AI assistant, for much of the code, the math checks and the writing. I chose the question and the direction, and I'm responsible for what's here.

## License

- **Code:** [MIT](LICENSE)
- **Text and figures:** [CC BY 4.0](LICENSE-docs.md)

*This project isn't affiliated with or endorsed by Kalshi, and nothing here is trading advice.*

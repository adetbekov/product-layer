# d1 eval: d1-ultra against d1.3-ultra on product-check decisions

Set: `bench/d1/set.jsonl`, 242 crowd steps (check-shop, 40 sessions) and 4 look screens (check-visual). Step quality is averaged over 20 draws of the sampled choice.

| Model | Thresholds (confident, band) | d1 decides | d1 wrong | Right route | Escalated, not needed | p50 / p95 s | $ per 1k requests | Failed requests |
|---|---|---|---|---|---|---|---|---|
| d1-ultra | shipped: 0.50, (0.20, 0.80) | 88.1% | 0.2% | 97.7% | 2.1% | 0.66 / 0.87 | 0.049 | 0 |
| d1.3-ultra | shipped: 0.50, (0.20, 0.80) | 89.3% | 0.1% | 99.1% | 0.8% | 0.60 / 0.81 | 0.049 | 0 |
| d1.3-ultra | re-tuned: 0.50, (0.20, 0.80) | 89.3% | 0.1% | 99.1% | 0.8% | 0.60 / 0.81 | 0.049 | 0 |

Re-tuned: the thresholds nearest the shipped ones at which d1.3-ultra is no worse than d1-ultra at the shipped ones (no more wrong d1 moves, at least as many d1 moves); the same values mean no change is needed. Latency: wall time of one request, 4 at a time, models interleaved. This run cost $0.0241.

Where the answers sit against the thresholds, same states (median [min, max]):

| Answer | Items | Threshold in d1.route | d1-ultra | d1.3-ultra |
|---|---|---|---|---|
| done | 'Order placed' pages: 25 | > 0.8: done | 0.99 [0.99, 1.00] | 1.00 [1.00, 1.00] |
| done | other pages: 217 | < 0.2: go on | 0.00 [0.00, 0.02] | 0.00 [0.00, 0.01] |
| quit | unfilled confirm form: 24 | 0.2-0.8: unsure, escalate | 0.04 [0.01, 0.68] | 0.19 [0.02, 0.77] |
| quit | other pages: 218 | < 0.2: go on | 0.01 [0.00, 0.50] | 0.01 [0.00, 0.25] |
| op confidence | all: 242 | < 0.5: escalate | 0.98 [0.45, 1.00] | 0.99 [0.43, 1.00] |
| click confidence | all: 242 | < 0.5: escalate | 0.96 [0.12, 1.00] | 0.99 [0.22, 1.00] |
| confusion score | all: 242 | >= 2.5: Sonnet | 0.08 [0.01, 1.13] | 0.07 [0.02, 1.47] |
| unlisted | all (no canvas in check-shop): 242 | > 0.8: escalate | 0.01 [0.00, 0.28] | 0.01 [0.00, 0.06] |

Step quality by page at the shipped thresholds (d1 decides / d1 wrong):

| Page | n | d1-ultra | d1.3-ultra |
|---|---|---|---|
| cart | 40 | 100% / 0.5% | 100% / 0.0% |
| catalog | 120 | 100% / 0.0% | 100% / 0.0% |
| checkout | 29 | 83% / 0.0% | 93% / 0.5% |
| confirm | 28 | 15% / 1.1% | 14% / 0.0% |
| done | 25 | 100% / 0.0% | 100% / 0.0% |

Look screens (`pc.py look --ask`): hidden controls flagged at seen p < 0.5, false alarms, and p of a control on screen but missing from the tree:

| Model | Screen | Hidden flagged | Visible flagged | Hidden controls, seen p | Unlisted p (truth) |
|---|---|---|---|---|---|
| d1-ultra | times | 0 / 0 | 0 / 5 | - | 0.03 (no) |
| d1-ultra | seats | 0 / 0 | 0 / 2 | - | 0.23 (yes) |
| d1-ultra | pay | 1 / 1 | 0 / 2 | Pay 3 200 ₸ 0.19 | 0.07 (no) |
| d1-ultra | done | 1 / 1 | 0 / 2 | Download ticket 0.01 | 0.07 (no) |
| d1.3-ultra | times | 0 / 0 | 0 / 5 | - | 0.17 (no) |
| d1.3-ultra | seats | 0 / 0 | 0 / 2 | - | 0.59 (yes) |
| d1.3-ultra | pay | 1 / 1 | 0 / 2 | Pay 3 200 ₸ 0.04 | 0.16 (no) |
| d1.3-ultra | done | 1 / 1 | 0 / 2 | Download ticket 0.01 | 0.14 (no) |

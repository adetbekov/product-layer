# product-check on d1.3-ultra (JEB-2619)

Date: 2026-12-09. The light decision tier of product-check moves from Liquid d1-ultra to d1.3-ultra. Both models got
the same d1 requests; this run measures how product-check's routing does with each at the shipped thresholds, and
which thresholds d1.3-ultra needs.

## What changed

- `scripts/d1.py`: default model `d1.3-ultra`. `PC_D1_MODEL` still overrides it, so going back to d1-ultra is an env
  change. `ask(..., model=)` lets one process ask several models (the eval).
- Thresholds stay as they are: `CONFIDENT` 0.5, `BAND` (0.2, 0.8), `FLOOR` 0.1, confusion >= 2.5 to Sonnet, and
  `look --ask` flags a control as hard to see below 0.5. Re-tuning on this set lands on the same values.
- `bench/d1_eval.py` and the fixed set `bench/d1/` (see `bench/README.md`).

## Setup

- **Steps (242).** Every d1 request of the JEB-2059 crowd run on check-shop (`../2026-11-01-product-check-cdp`: 20
  personas, variants A and B, 40 sessions). `d1_eval.py capture` replayed the sessions' 242 actions on the cdp engine
  and rebuilt each request as crowd.py sent it: persona, goal, recent actions, page, controls, screenshot and the
  same questions. Haiku's think-aloud notes were not kept, so the recent actions show only Haiku's commands.
- **Labels from the fixture, not from a model.** On each page the right moves for this goal: the "Add" buttons for the
  items not in the cart yet, then the cart link, Checkout, Continue once email and password are filled, Place order,
  done on "Order placed". On the unfilled confirm form, handing the step to a model that can type and quitting are
  both right. Escalating elsewhere is never wrong, only slower and dearer.
- **Look screens (4).** `pc.py look --ask` on check-visual: times, seats (canvas seat map, not in the tree), payment
  (pale "Pay 3 200 ₸"), booked ("Download ticket" off screen). Labels from the planted bugs.
- **Run.** 246 items x 2 models = 492 requests from the agent runtime, 4 at a time, models interleaved in one shuffled
  queue. 0 failures. 1 165 input tokens per request on average for both models. Total bill $0.0241.
- **Routing.** `score` passes every answer through `d1.route`, as a crowd run does, 20 times per item with different
  seeds (the click and the operation are drawn from their probabilities), and averages.
- **Replay check.** Today's d1-ultra answers send 239 of 242 steps to the same tier (d1 or escalation) as the recorded
  run of 2026-11-01. The rebuilt requests are the ones crowd.py sent.

## Results (`report.md`)

| Model | Thresholds (confident, band) | d1 decides | d1 wrong | Right route | Escalated, not needed | p50 / p95 s | $ per 1k requests |
|---|---|---|---|---|---|---|---|
| d1-ultra | shipped: 0.50, (0.20, 0.80) | 88.1% | 0.2% | 97.7% | 2.1% | 0.66 / 0.87 | 0.049 |
| d1.3-ultra | shipped: 0.50, (0.20, 0.80) | 89.3% | 0.1% | 99.1% | 0.8% | 0.60 / 0.81 | 0.049 |
| d1.3-ultra | re-tuned: 0.50, (0.20, 0.80) | same | same | same | same | same | same |

- Re-tuning searches 504 threshold settings for the one nearest the shipped values at which d1.3-ultra is no worse
  than d1-ultra at the shipped values (no more wrong d1 moves, at least as many d1 moves). The shipped values already
  qualify, so nothing moves.
- Paired by step, d1.3-ultra decides 1.1 pp more steps itself (90% bootstrap interval 0.4 to 1.9 pp) and routes 1.4 pp
  more steps right (0.7 to 2.2 pp). Its share of wrong moves is not different (-0.1 pp, -0.4 to +0.1). The intervals
  treat steps as independent; they are not (the same five pages repeat across personas), so read them as a direction.
- Where the models differ: on one checkout step (A-p02-8) d1-ultra answered "type" and escalated, d1.3-ultra clicks
  Place order (and in 3 of 20 draws "Delivery terms", the fixture's dead end). d1-ultra's few wrong draws were
  go-backs on the confirm form and on the cart, and a click on the cart link while on the cart.
- Latency: d1.3-ultra is about 60 ms faster at p50 and p95. Cost per request is identical (same price, same tokens).

## Calibration on the same states

| Answer | Steps | What `d1.route` does | d1-ultra, median [min, max] | d1.3-ultra |
|---|---|---|---|---|
| done | "Order placed": 25 | > 0.8: done | 0.99 [0.99, 1.00] | 1.00 [1.00, 1.00] |
| done | other pages: 217 | < 0.2: go on | 0.00 [0.00, 0.02] | 0.00 [0.00, 0.01] |
| quit | unfilled confirm form: 24 | 0.2-0.8: unsure, escalate | 0.04 [0.01, 0.68] | 0.19 [0.02, 0.77] |
| quit | other pages: 218 | < 0.2: go on | 0.01 [0.00, 0.50] | 0.01 [0.00, 0.25] |
| op confidence | all: 242 | < 0.5: escalate | 0.98 [0.45, 1.00] | 0.99 [0.43, 1.00] |
| click confidence | all: 242 | < 0.5: escalate | 0.96 [0.12, 1.00] | 0.99 [0.22, 1.00] |
| confusion score | all: 242 | >= 2.5: Sonnet | 0.08 [0.01, 1.13] | 0.07 [0.02, 1.47] |
| unlisted | all: 242 | > 0.8: escalate | 0.01 [0.00, 0.28] | 0.01 [0.00, 0.06] |

The calibration did shift where the answer is a judgement: d1.3-ultra gives a hurried persona on the re-asked
password form a higher quit probability (median 0.19 against 0.04), so more of those steps land in the unsure band
and go to Haiku, which is a right route there. It is also more decided on the clear cases (done, clicks, unlisted).
No value moved across a threshold where it would turn a right route into a wrong one.

## Look screens (`pc.py look --ask`)

| Screen | Truth | d1-ultra | d1.3-ultra |
|---|---|---|---|
| payment | "Pay 3 200 ₸" hard to see | seen 0.19, flagged | seen 0.04, flagged |
| booked | "Download ticket" off screen | seen 0.01, flagged | seen 0.01, flagged |
| all four | 11 visible controls | 0 flagged | 0 flagged |
| seats | canvas seat map not in the tree | unlisted 0.23 (others <= 0.07) | unlisted 0.59 (others <= 0.17) |

Both models flag both hidden controls at the 0.5 cut with no false alarms. d1.3-ultra separates the canvas better,
but neither model reaches 0.8, the cut at which a crowd step escalates to Haiku; with one canvas screen that is a lead,
not a threshold to tune.

## Limits

- One flow (check-shop, five pages) and 20 personas; labels are about this goal. Thresholds still need a real A/B
  before they are trusted on other products (as in JEB-2058).
- Look screens: four screens, two hidden controls, one canvas. The seat could not be picked by ref, so the payment
  and booked screens show "none" as the seat.
- A rebuild of the set (`capture`) is deterministic except for the text caret: in one of two captures one confirm-form
  screenshot differed by the caret's blink. The answers here belong to the committed set.
- Latency is measured from the agent runtime with 4 requests in flight; the eval does not cover Liquid capacity blips.

## Reproduce

```bash
python bench/d1_eval.py capture                       # only to rebuild bench/d1/ (needs Chrome)
LIQUID_AI_API_KEY=... python bench/d1_eval.py run --out bench/results/2026-12-09-d1.3-ultra \
  --model d1-ultra --model d1.3-ultra                 # 492 requests, about 80 s, $0.024
python bench/d1_eval.py score --out bench/results/2026-12-09-d1.3-ultra --model d1-ultra --model d1.3-ultra
```

Files: `answers-<model>.jsonl` (every answer with its latency, tokens and cost), `report.md` (written by `score`),
`tuned.json` (re-tuned thresholds and the d1-ultra baseline).

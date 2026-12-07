# UX bench report

Arms: `v0.2`, `candidate`. Steps recorded: 4. Blind verdicts: 4.

## Objective metrics

| Metric | v0.2 | candidate |
|---|---|---|
| Solved, hidden checks | 1/2 | 2/2 |
| check `structure` passed | 1/2 | 2/2 |
| check `dead_ends` passed | 1/1 | 2/2 |
| check `steps` passed | 1/1 | 2/2 |
| check `states` passed | 1/1 | 2/2 |
| check `render` passed | — | — |
| check `asks` passed | 1/1 | 2/2 |
| check `nav` passed | — | — |
| check `actions` passed | — | — |
| User steps, all flows (mean) | 1 | 2 |
| Asks on the happy path (mean) | 0 | 2 |
| Screens (mean) | 11 | 10 |
| Spec lines (mean) | 213.5 | 192 |
| Files out of scope (total) | 0 | 0 |
| Questions in replies (total) | 0 | 0 |
| Tokens per step (mean) | 50347.5 | 52673.5 |
| Tokens per solved step | 100695.0 | 52673.5 |
| Time per step, min (mean) | 1.5 | 1.2 |
| Cost, $ (total) | — | — |

## Per case: hidden checks

| Case | v0.2 | candidate |
|---|---|---|
| stb-split-flow | 1/2 (structure) | 2/2 |

## Blind X/Y review (1-5, both orders)

| Criterion | v0.2 | candidate |
|---|---|---|
| success | 5 | 4.8 |
| flow | 3.5 | 3.5 |
| states | 4.2 | 3.8 |
| ia | 4 | 3 |
| asks | 4.2 | 4 |
| fit | 4 | 3.2 |
| handoff | 4 | 3 |
| scope | 3.5 | 4.2 |
| clarity | 4 | 4 |
| **overall wins** | 3 | 1 |

Ties: 0.

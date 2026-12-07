# UX bench report

Arms: `v0.2`, `rc2`. Steps recorded: 4. Blind verdicts: 4.

## Objective metrics

| Metric | v0.2 | rc2 |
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
| User steps, all flows (mean) | 1 | 1 |
| Asks on the happy path (mean) | 0 | 2.5 |
| Screens (mean) | 11 | 10.5 |
| Spec lines (mean) | 213.5 | 225.5 |
| Files out of scope (total) | 0 | 0 |
| Questions in replies (total) | 0 | 0 |
| Tokens per step (mean) | 50347.5 | 56679.5 |
| Tokens per solved step | 100695.0 | 56679.5 |
| Time per step, min (mean) | 1.5 | 1.7 |
| Cost, $ (total) | — | — |

## Per case: hidden checks

| Case | v0.2 | rc2 |
|---|---|---|
| stb-split-flow | 1/2 (structure) | 2/2 |

## Blind X/Y review (1-5, both orders)

| Criterion | v0.2 | rc2 |
|---|---|---|
| success | 4.5 | 4.8 |
| flow | 3.5 | 4 |
| states | 3.5 | 3.5 |
| ia | 3 | 4 |
| asks | 4 | 4.5 |
| fit | 3 | 4 |
| handoff | 3.2 | 3.5 |
| scope | 3.2 | 4.2 |
| clarity | 4 | 4 |
| **overall wins** | 0 | 4 |

Ties: 0.

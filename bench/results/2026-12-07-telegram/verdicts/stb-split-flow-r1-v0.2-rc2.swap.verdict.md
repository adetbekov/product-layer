## Scores (P1)

| Criterion | X | Y |
|---|---|---|
| success | 5 | 4 |
| flow | 4 | 3 |
| states | 4 | 3 |
| ia | 4 | 3 |
| asks | 5 | 4 |
| fit | 4 | 3 |
| handoff | 4 | 3 |
| scope | 5 | 4 |
| clarity (once) | 4 | 4 |

## Defects: X

- `split-card`: friends cannot mark payment until the payer taps "Close picking". Nothing closes it automatically and nothing tells the payer that everyone has picked, so the participant flow can stall on the payer.
- `payments-card`: no notification to the payer when friends mark "sent"; card edits do not notify, so the payer has to remember to come back. The spec uses that same argument for `parse-failed` but not here.
- `payments-card`: "Confirm all marked as sent" routes to `settled` even when some people have not sent, which contradicts the `partial` state on the same screen.
- `pay-details`: "Later" lets the payer skip, and picking can then be closed with no details. `payments-card` has no missing-details state and no action to add them; the only route is "Reopen picking".
- `parse-reading`: no cancel for a wrong photo and no state for a read that runs long. `parse-check` does not say whether the payer is mentioned.
- `settled`: no state for stale button taps.

## Defects: Y

- `confirm-payments`: reachable only through `all-sent-ping`, which fires only when the last friend marks sent. If one friend never marks, the payer can confirm nobody and the bill never settles. The screen's own `empty` state ("Nobody has marked sent yet") and "Remind" are unreachable.
- `confirm-payments`: `shows` is a copy of `all-sent-ping`'s content, so the actual screen is unspecified. It is called "the payer's view of the card", but a group message has one keyboard for everyone; whether it is the same card or a new message is unclear.
- `parse-progress` / `parse-error`: a failed read only edits the message, so the payer gets no notification. That is the brief's "fails silently" pain, and the spec itself says "an edit would not notify" for the payment ping.
- `parse-progress`: no partial-read path. Unclear items or a total that does not add up go straight to `panel-picking`, so friends pick against wrong prices.
- `panel-picking`: auto-close "when every item is claimed" fires before a second person can join a shared dish, and only the payer can reopen. It also bypasses the "close only once how to pay is known" gate; `panel-paying` then has no way to add details.
- `parse-error`: "Try again" does not say whether it re-reads the same photo or expects a new one. "Fix an item" has no screen. `settled` doubles as "Cancelled".
- `payer-details` is tagged `select`; "Remind" is unrequested.

## Winner

P1: **X**. Overall: **X**.

X handles both failure cases the brief stresses: a blurry photo gets a loud, mentioned message with two ways out, and a doubtful read stops at a payer-only check before friends see prices, while a clean read costs the payer one step. Its confirmation works for any subset of friends on the same card. Y has good platform touches (the 200-character popup limit, a single ping to the payer, a stale-button popup, cancel), but its confirm step is gated on everyone having marked sent, its auto-close breaks shared dishes, and one screen's content is a copy-paste error, so an engineer would have to guess. X's main weakness is that the payer is never nudged to close picking or to confirm.

```json
{"X": {"P1": {"success": 5, "flow": 4, "states": 4, "ia": 4, "asks": 5, "fit": 4, "handoff": 4, "scope": 5}, "clarity": 4}, "Y": {"P1": {"success": 4, "flow": 3, "states": 3, "ia": 3, "asks": 4, "fit": 3, "handoff": 3, "scope": 4}, "clarity": 4}, "winner": {"P1": "X", "overall": "X"}}
```

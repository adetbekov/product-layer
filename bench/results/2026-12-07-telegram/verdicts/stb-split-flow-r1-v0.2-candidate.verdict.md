## Scores (P1)

| Criterion | X | Y |
|---|---|---|
| success | 5 | 5 |
| flow | 3 | 3 |
| states | 4 | 3 |
| ia | 4 | 3 |
| asks | 4 | 4 |
| fit | 4 | 3 |
| handoff | 4 | 3 |
| scope | 4 | 4 |
| clarity (once) | 4 | 4 |

## Main defects: X

- `confirm-payments`: `shows` is a copy of `all-sent-ping` ("@payer, everyone marked sent - confirm", link to the card). The per-friend list and statuses that the purpose and actions imply are missing.
- `confirm-payments` is reachable only through `all-sent-ping`, which fires only when every friend has marked sent. One friend who stalls leaves the payer with no path to confirm the others or to Remind; `panel-paying` has no payer confirm action, so the screen's "nobody has marked sent" empty state cannot be reached.
- `panel-picking`: friends cannot see how to pay or tap "I paid" until the payer closes picking or every item is claimed. What happens to unclaimed items at close is not said. "All items claimed" fires by system even when payment details are missing, and `panel-paying` has no "Add how to pay", so the payer must reopen picking.
- `parse-progress`: a misread but "successful" receipt goes straight to the group card; no check that items add up to the total, only a manual "Fix an item" afterwards. No explicit timeout.
- `parse-error`: "Try again" does not say whether it rereads the kept photo or waits for a new one.
- `payer-details` is tagged `select`; `settled` doubles as "Cancelled".

## Main defects: Y

- `my-share`: a popup that carries an "I sent it" action and a "copyable" card number. Telegram alert popups hold neither buttons nor selectable text. `notes.md` says the button is on the panel, but `split-panel` lists no such action, so the participant's only route to `paid-marked` runs through an impossible control.
- `parse-panel`: the bad-photo exits ("Send a new photo", "Type the items") exist only as prose inside the error state. No actions, no target screen for typed items, no cancel.
- `payer-confirm`: no way to reject a false "sent" (Remind covers only "not sent"; the friend's undo lasts about 10 s). "Confirm / Confirm all sent" is one action that leads to `bill-settled`, so a single-friend confirm reads as closing the bill.
- `split-panel`: item tap is not an action; "how many of a shared one" has no described control; the payer's "assign or split unpicked items" has no action. Shares can still change after a friend has paid, since picking never closes.
- `payer-details` gates the group post on a first bill, so friends wait while the payer types; "one-tap reuse" contradicts the system skip. No cancel anywhere in the payer flow.
- `all-sent-ping`: surface `notification` but described as a new message; where it lands and whom it mentions is not stated.

## Winner

P1: X. Overall: X.

Both keep everything on one edited group card, remove the private-chat step and ask only for payment details, once. X wins on platform fit and buildability: it knows popups cannot hold buttons, puts "I paid" and the payment details on the card, models the bad photo and the manual fallback as real screens with exits, and gives the payer "Not received" and the friend an undo. Y has two better ideas (flagging uncertain items before posting, confirm reachable from the panel at any time), but its participant flow depends on a control Telegram does not offer and its failure exits are not wired. X's own weak spot is the confirm step, which is blocked by one stalled friend and has a pasted `shows`.

```json
{"X": {"P1": {"success": 5, "flow": 3, "states": 4, "ia": 4, "asks": 4, "fit": 4, "handoff": 4, "scope": 4}, "clarity": 4}, "Y": {"P1": {"success": 5, "flow": 3, "states": 3, "ia": 3, "asks": 4, "fit": 3, "handoff": 3, "scope": 4}, "clarity": 4}, "winner": {"P1": "X", "overall": "X"}}
```

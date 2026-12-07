## Scores (P1)

| | success | flow | states | ia | asks | fit | handoff | scope | clarity |
|---|---|---|---|---|---|---|---|---|---|
| X | 5 | 4 | 4 | 3 | 4 | 3 | 3 | 4 | 4 |
| Y | 5 | 3 | 4 | 4 | 4 | 5 | 4 | 4 | 4 |

## Defects: X

- `parse-panel`: the error state names the buttons "Send a new photo" and "Type the items", but neither is an action and no manual-entry screen exists. The bad-photo way out is promised, not specified.
- `my-share`: it is a popup, yet it carries the action "I sent it" and a "copyable" card number. Telegram popups hold neither buttons nor copyable text, and `notes.md` itself says the button sits on the panel, so the yaml contradicts the notes.
- `split-panel`: picking never closes. A friend can read a share and pay, then a later pick on a shared item changes the amount. The field "how many of a shared one" has no mechanism, and the partial state's "assign or split evenly" has no action.
- `payer-details`: on the first bill it sits between the parse and the group post, so the whole group waits on the payer's typing.
- `paid-marked`: undo lasts about 10 s only; a mis-tap after that cannot be corrected by the friend. `payer-confirm` has no "not received" path.
- `all-sent-ping`: surface is "notification" with no statement of where it lands, although DMs are ruled out.

## Defects: Y

- `confirm-payments`: reachable only from `all-sent-ping`, which fires only when everyone has marked sent. If one friend never marks, the payer can neither confirm the others nor reach Remind; its empty state ("nobody has marked sent yet") is unreachable. `panel-paying` needs a payer-only Confirm action.
- `confirm-payments`: `shows` is a copy of `all-sent-ping` (the ping text and a link), not the per-friend list the purpose describes.
- `panel-picking` to `panel-paying`: the close is an edit, which does not notify, so friends are not told to come back and pay. The participant flow breaks into two visits with no trigger for the second.
- `panel-picking`: "Close picking" does not say what happens to unclaimed items. The automatic close can fire before payment details exist, leaving friends on the `my-share` error with no nudge to the payer.
- `panel-picking`: the parse goes to the group with no uncertainty marking or total check; the payer's "Fix an item" is the only guard.
- `parse-error`: "Try again" does not say whether it re-reads the same photo or waits for a new one.

## Winner

P1: Y. Overall: Y.

Both keep everything on one edited group card and remove the private-chat step, and both answer the photo at once. Y fits Telegram more accurately (popup as a short tap answer, "I paid" on the card, payment details on the card where they can be copied, one mention ping) and specifies the failed-photo path as real screens with actions, so an engineer guesses less. Y also costs the payer zero taps before the card is up and defers the details question. X has the better confirmation path (the payer can confirm at any time and Remind is reachable) and the better partial-parse review, but its popup contradictions and the missing manual-entry screen weigh more than Y's gated confirmation, which is one added action away from fixed.

```json
{"X": {"P1": {"success": 5, "flow": 4, "states": 4, "ia": 3, "asks": 4, "fit": 3, "handoff": 3, "scope": 4}, "clarity": 4}, "Y": {"P1": {"success": 5, "flow": 3, "states": 4, "ia": 4, "asks": 4, "fit": 5, "handoff": 4, "scope": 4}, "clarity": 4}, "winner": {"P1": "Y", "overall": "Y"}}
```

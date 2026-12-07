## Scores (P1)

| Criterion | X | Y |
|---|---|---|
| success | 5 | 5 |
| flow | 4 | 4 |
| states | 4 | 4 |
| ia | 3 | 4 |
| asks | 4 | 4 |
| fit | 4 | 3 |
| handoff | 3 | 4 |
| scope | 5 | 3 |
| clarity (once) | 4 | 4 |

## Defects: X

- `split-panel`: "unpicked items stay visible" but no rule for who pays for them, and no rule for an item two friends tap. The share maths is left to the engineer.
- `split-panel`: a doubtful reading is posted straight away ("Check 2 items"), so friends can pick and pay on wrong prices before the payer fixes them. "currency (change)" is offered but not designed.
- `paid-marked`: "toast with Undo" cannot be built; a Telegram toast carries no button. Undo needs a home on the card.
- `confirm-payments`: unclear whether it replaces the shared card or is a separate message ("Back to the split" suggests a swap, which would take item buttons away from friends still picking). The Confirm action points to `settled` even when only some are confirmed. No "not received" path when a friend marked sent but no money came.
- `parse-failed`: typing items has no screen of its own; "Type the items" jumps to `parse-progress` and the typed-text error sits on the failure screen.
- `payer-ping`: "told once" versus a per-friend line ("Aida marked...") leaves the ping frequency open.
- `payer-details`: rejects anything that is not a card or phone number, which blocks free-form answers such as a bank name plus phone.

## Defects: Y

- `my-share`: payment details live only in a popup. A card or phone number in a Telegram alert cannot be copied, and `bill-panel` does not show a pay-to line. This hurts the one moment where the friend must act outside Telegram.
- `bill-panel`: no way for the payer to fix a line after the split is posted, although `item-toggled` has an error for "payer edited".
- `reminder`, `unsettled-choice`: not requested; the reminder adds a group message, against the noise pain point.
- `confirm-prompt`: the action "Close with unpaid shares" has no button in `shows`. "Confirm one by one" is a mode choice that costs an extra tap compared with per-row buttons.
- `confirm-list`: "Not received" has no stated effect on the friend's status or any notice to them; unclear whether it edits the prompt or is a new message.
- `payer-photo`: the "error" is the bot staying silent, so a payer who forgets the mention gets no way out.
- `item-toggled`: a popup on every item tap; toast versus modal alert is not said, and a modal per tap would add a dismiss per item.
- Several user actions lack `by`; no `nav` key.

## Winner

P1: X. Overall: X, narrowly.

Both specs hit the brief: one live card edited in place, picks and shares inside the group with no private chat, a visible parse state and a failure message with retake or type-in. Y is the better-separated and better-specified document (a review gate only on doubtful readings, explicit rules for shared and unclaimed items, a reject path), but it adds reminders and a close-with-debts decision nobody asked for, and it hides the pay-to details in a popup that cannot be copied. X stays inside the request, keeps the pay-to line on the card, lets the payer fix items after posting and uses a private ping to keep the group quiet. X's gaps (share rules, the impossible toast Undo, the confirm view's relation to the card) are real and should be closed before build.

```json
{"X": {"P1": {"success": 5, "flow": 4, "states": 4, "ia": 3, "asks": 4, "fit": 4, "handoff": 3, "scope": 5}, "clarity": 4}, "Y": {"P1": {"success": 5, "flow": 4, "states": 4, "ia": 4, "asks": 4, "fit": 3, "handoff": 4, "scope": 3}, "clarity": 4}, "winner": {"P1": "X", "overall": "X"}}
```

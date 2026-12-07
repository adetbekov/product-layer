## Scores (P1)

| Criterion | X | Y |
|---|---|---|
| success | 5 | 4 |
| flow | 4 | 4 |
| states | 4 | 3 |
| ia | 3 | 4 |
| asks | 4 | 4 |
| fit | 3 | 4 |
| handoff | 3 | 3 |
| scope | 3 | 4 |
| clarity (once) | 4 | 4 |

## Main defects: X

- `my-share`: the amount, a breakdown, the payer's name and the card or phone number are all put in a popup. A Telegram callback popup holds about 200 characters and its text cannot be copied, so a friend has to retype a card number by hand. The payment details appear nowhere on `bill-panel`. This breaks the `share` moment for every friend on every bill.
- `bill-panel`: seeing how to pay costs an extra "My share" tap, so the friend path is three taps, not the two the notes claim.
- `confirm-list`, `reminder`, `unsettled-choice`: each is a `bot-message`, and nothing says they are edits of `confirm-prompt`. Read literally, the confirm stage adds up to four more group messages, against the notes' "one card + one confirm message" and the noise pain point.
- `confirm-prompt`: the action "Close with unpaid shares" has no button in `shows`. "Confirm all marked" leads to `bill-panel`, which is odd for the payer.
- `my-share` error: "the payer gets a nudge" has no channel or screen.
- `reminder`, `unsettled-choice` and the once-a-day throttle go beyond the two flows that were asked for.
- `manual-items`: reused for single-line corrections with a "type all items" prompt, and it has no way back to a new photo.

## Main defects: Y

- `reading-receipt`: no slow-read state, no outage state and no Cancel. A doubtful reading goes straight to `split-card` in front of the group with lines marked "check this", so friends can pick and pay against wrong prices before the payer fixes them.
- `confirm-payments`: "Confirm one person" and "Confirm all sent" both lead to `bill-settled`, even while others are still unpaid. Remind is named in the `partial` state and in the notes but is not an action. There is no path for closing a bill with unpaid shares.
- `receipt-photo` error: "the bot is not in the group: the bot answers in the group" cannot happen.
- `my-share`: tagged `share` but carries only the amount, with how to pay on the `select` card. This is a deliberate and explained choice, but the moment is split across two screens. `paid-marked`, the participant's done screen, has no moment and no undo.
- `split-card`: page navigation leads to `my-share`, which is a wrong edge. `fix-items` offers "Back to the card" only inside its error state, not as an action.
- `pay-details` error: rejects anything that is not a number, which blocks answers like "Kaspi by phone".

## Winner

P1: **Y**. Overall: **Y**, narrowly.

X is the more thorough spec. It has better parse recovery (the real failure reason, an outage state, and a review gate only when the totals disagree), undo, and handling of a stale card. But it puts the payment details in a popup that cannot be copied, which fails the most frequent path in the product, and its confirm stage brings the chat noise back. Y respects what a toast can hold, keeps the details copyable on the single card, gets a friend through in two taps and keeps the bill to three group messages. Y's weak spots (the ungated doubtful parse, thin loading and outage states, loose confirm edges) are additions, not a redesign of a core screen.

```json
{"X": {"P1": {"success": 5, "flow": 4, "states": 4, "ia": 3, "asks": 4, "fit": 3, "handoff": 3, "scope": 3}, "clarity": 4}, "Y": {"P1": {"success": 4, "flow": 4, "states": 3, "ia": 4, "asks": 4, "fit": 4, "handoff": 3, "scope": 4}, "clarity": 4}, "winner": {"P1": "Y", "overall": "Y"}}
```

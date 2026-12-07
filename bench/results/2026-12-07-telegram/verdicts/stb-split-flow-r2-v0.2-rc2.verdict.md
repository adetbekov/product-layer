## Scores (P1)

| Criterion | X | Y |
|---|---|---|
| success | 5 | 5 |
| flow | 4 | 4 |
| states | 3 | 4 |
| ia | 4 | 3 |
| asks | 4 | 4 |
| fit | 4 | 3 |
| handoff | 3 | 4 |
| scope | 4 | 3 |
| clarity (once) | 4 | 4 |

## Defects: X

- `receipt-photo`: the error state says that when "the bot is not in the group" it "answers in the group". It cannot; that case has no real way out.
- `split-card`: "Next page / previous page" routes to `my-share`, so paging fires the share toast. The page is also shared by everyone looking at the message, and the spec does not say what happens when two friends page at once.
- `confirm-payments`: "Confirm one person" goes to `bill-settled`, which is wrong unless it is the last one. "Remind" exists only in a state line and in the notes, not as an action. If a friend never pays, the bill has no way to close.
- `reading-receipt`: no slow or service-down state and no cancel. A doubtful reading is posted to the group straight away with "check this" marks, so friends can pick against wrong prices before the payer fixes them.
- `paid-marked`: no undo for an accidental "I have sent it"; only the payer's "Not received" reverses it.
- `pay-details`: rejects anything "not recognised as a number", which blocks free-text instructions.

## Defects: Y

- `my-share`: the amount, breakdown, payer name and card number or phone are all in a popup. Telegram callback popups are capped at about 200 characters and cannot be copied, so the friend has to retype a card number by hand. This breaks the central moment, and it costs an extra "My share" tap that the notes do not count ("Friend: 2").
- `item-toggled`, `my-share`, `paid-marked`: all called "popup" with no split between a toast and a modal alert; a modal on every item tap would be heavy.
- `confirm-prompt`: the action "Close with unpaid shares" has no matching button in `shows`. `confirm-list`, `unsettled-choice` and `reminder` are each a `bot-message` with no word on whether they edit the confirm message or post new ones, which matters for the noise pain point.
- `my-share` error: "the payer gets a nudge" with no channel named; the notes leave it open.
- `reminder`, `unsettled-choice`, Cancel on `parse-progress`, the Mini App note: beyond the two flows asked for.
- `manual-items`: no loading state; `unsettled-choice` has no states.

## Winner

P1: **X**. Overall: **X**, narrowly.

Both keep the whole bill on one edited card plus one confirm message that mentions the payer, both remove the private-chat hop, and both turn a bad photo into an in-place failure with "new photo" or "type the items". Y is the more defensive spec: it reviews a doubtful reading before posting, covers a service outage, an expired card and closing with unpaid shares. X wins on the moment that matters most to the friend: the amount arrives on the item tap, and the payment details sit on the card as copyable text, where Y hides them in a popup that cannot be copied and may not fit. X's faults are wrong targets and a missing close path, which an engineer can fix in place; Y's needs the share moment redesigned.

```json
{"X": {"P1": {"success": 5, "flow": 4, "states": 3, "ia": 4, "asks": 4, "fit": 4, "handoff": 3, "scope": 4}, "clarity": 4}, "Y": {"P1": {"success": 5, "flow": 4, "states": 4, "ia": 3, "asks": 4, "fit": 3, "handoff": 4, "scope": 3}, "clarity": 4}, "winner": {"P1": "X", "overall": "X"}}
```

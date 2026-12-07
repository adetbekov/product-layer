## Scores (P1)

| Criterion | X | Y |
|---|---|---|
| success | 5 | 4 |
| flow | 4 | 3 |
| states | 5 | 4 |
| ia | 4 | 3 |
| asks | 5 | 4 |
| fit | 4 | 3 |
| handoff | 4 | 3 |
| scope | 3 | 4 |
| clarity (once) | 4 | 4 |

## Defects: X

- `bill-panel`: once a clean-looking parse is posted, the payer has no action to fix a misread line. `manual-items` says it is "also used to fix a wrong line" but is reachable only from `parse-check` and `parse-failed`; `item-toggled` even has an error for "payer edited" that nothing can trigger.
- `my-share`: how to pay (card or phone number) lives only in a popup, which cannot be copied and is short; the card itself carries no pay-to line.
- `reminder`, `unsettled-choice`, and the "Close with unpaid shares" path were not requested; `reminder` also adds group messages, working against the noise pain point.
- `confirm-prompt`: the action "Close with unpaid shares" has no matching button in `shows`; `confirm-list` does not say whether it edits the confirm message or posts a new one.
- `my-share` error: "the payer gets a nudge" has no defined surface.
- Pagination for long receipts is only in notes, not on `bill-panel`.

## Defects: Y

- `confirm-payments`: it shares the one group card with `split-panel` ("Back to the split", "others see the same list read-only"), so when the payer opens it, friends lose the item buttons mid-pick. One message cannot show two views.
- `confirm-payments`: "Confirm (one or all marked)" goes to `settled` even for a single confirmation; there is no "not received" answer, so a false "I paid" has no way out.
- `parse-progress`: a readable but doubtful receipt goes straight to `split-panel`; total-versus-items mismatch is never checked, and friends can pick and pay against wrong prices before the payer notices "Check 2 items".
- `parse-failed`: "Type the items" jumps to `parse-progress` with no screen where the typing happens; `receipt-photo` has a second, separate "not a receipt" reply that duplicates it.
- `paid-marked`: a toast "with Undo" is not possible in Telegram (toasts carry no buttons); `split-panel` error "pick is kept locally" assumes client state a bot does not have.
- `split-panel`: "currency (change)" is a control with no target and nothing to ask (the receipt gives it); the rules for shared and unpicked items are missing, so shares cannot be computed.
- `payer-ping`: "told once" (per bill or per payment?) is unclear, and the private-message variant needs a link back to a group message.
- `paid-marked`, `payer-details`, `settled` carry no moment.

## Winner

P1: **X**. Overall: **X**.

X reads the receipt, gates posting only when the reading is doubtful, names the real failure reason with two exits, and keeps every personal answer in a popup while one extra message pings the payer; its states are thorough and its transitions are buildable as written. Y has a slightly tighter participant path (each item tap already returns the share and pay-to, and pay-to sits on the card) and better scope discipline, but its confirmation step collides with the shared card, has no rejection path, and several transitions and rules are left for the engineer to guess. X's main costs are unrequested reminder and close screens and the missing post-publish fix.

```json
{"X": {"P1": {"success": 5, "flow": 4, "states": 5, "ia": 4, "asks": 5, "fit": 4, "handoff": 4, "scope": 3}, "clarity": 4}, "Y": {"P1": {"success": 4, "flow": 3, "states": 4, "ia": 3, "asks": 4, "fit": 3, "handoff": 3, "scope": 4}, "clarity": 4}, "winner": {"P1": "X", "overall": "X"}}
```

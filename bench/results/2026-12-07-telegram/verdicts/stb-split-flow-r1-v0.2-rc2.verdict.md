## Scores (P1)

| Criterion | X | Y |
|---|---|---|
| success | 4 | 5 |
| flow | 3 | 4 |
| states | 3 | 4 |
| ia | 3 | 4 |
| asks | 4 | 5 |
| fit | 3 | 4 |
| handoff | 3 | 4 |
| scope | 3 | 4 |
| clarity (once) | 4 | 4 |

## Main defects: X

- `confirm-payments`: reachable only through `all-sent-ping`, which fires only when the last friend marks sent. If one friend never marks, the payer cannot confirm anyone. Its own empty state ("Nobody has marked sent yet", with Remind) describes a situation the graph cannot reach.
- `confirm-payments`: `shows` is a copy of the `all-sent-ping` text, so the screen's real content (rows, statuses) is undefined. "The payer's view of the card" is not something a group message can be.
- `panel-picking`: auto-closes "when every item is claimed" while notes say shared dishes split equally. The first claimer of the last dish closes picking before the second person taps. It can also close before payment details exist, and `panel-paying` has no way to add them (only Reopen picking, then Add how to pay).
- `parse-error`: delivered as an edit of the same message. X itself says elsewhere "an edit would not notify", so the payer who looked away still waits, which is the interview pain. "Try again" does not say whether it re-reads the kept photo or expects a new one.
- No partial-read path: a receipt read with wrong or missing lines goes straight to friends; "Fix an item" loops on `panel-picking` with no screen for the input.
- `payer-details`: no Later or Cancel; the only exit is sending details.
- `panel-paying`: "shown only to people who picked items" and "payer only, shown only if" cannot be done on a shared inline keyboard.
- Scope: Remind and Cancel were not asked for; `settled` doubles as "Cancelled".

## Main defects: Y

- `payments-card`: no notification to the payer when friends mark sent (edits are silent, as Y notes for parse); the payer has to remember to look. There is also no "not received" action, so a wrong "sent" mark can only sit unconfirmed.
- `payments-card`: "Pay to" is assumed present, but `split-card` lets the payer close picking after tapping Later on `pay-details`; the missing-details state is designed only on `split-card`.
- `parse-failed`: posted as a new message, but what happens to the original `parse-reading` card is not said (orphan "Reading..." card). No cancel anywhere before the split.
- `items-text`: always returns through `parse-check`, so a one-line fix from `split-card` costs an extra "Looks right" tap.
- `split-card`: the "Close picking" user action and "The payer closed picking" system action duplicate each other; the `share` moment sits on a popup and on `pay-details`, while the copyable pay-to lives on screens tagged `select` and `confirm`.

## Winner

P1: **Y**. Overall: **Y**.

Both put everything on one edited group card with popup answers, so friends never open a private chat and taps are equal (1 per item plus one "sent"). Y wins on the receipt path: a failed read notifies the payer by mention, a doubtful read stops at a payer-only check before friends see prices, a clean read costs the payer nothing, and a service outage has its own exit. X's confirm step is broken as drawn (unreachable until everyone has marked sent, with placeholder content) and its auto-close conflicts with shared dishes, which an engineer would have to redesign rather than build. Y's gaps (no payer ping on "sent", no reject) are omissions, not contradictions.

```json
{"X": {"P1": {"success": 4, "flow": 3, "states": 3, "ia": 3, "asks": 4, "fit": 3, "handoff": 3, "scope": 3}, "clarity": 4}, "Y": {"P1": {"success": 5, "flow": 4, "states": 4, "ia": 4, "asks": 5, "fit": 4, "handoff": 4, "scope": 4}, "clarity": 4}, "winner": {"P1": "Y", "overall": "Y"}}
```

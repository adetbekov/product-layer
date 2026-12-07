# Telegram module on `stb-split-flow`, 2026-12-07 (JEB-2542)

The final module (rc2) passes the hidden checks 2/2 and wins the blind review against v0.2 4 : 0 on this case. The
first candidate (rc1) passed the checks but lost the review 1 : 3 and was replaced. Results: [report.md](report.md)
(all arms), [report-v0.2-rc2.md](report-v0.2-rc2.md), [report-v0.2-candidate.md](report-v0.2-candidate.md) (rc1),
[runs.tsv](runs.tsv), `verdicts/`.

## What ran

- Driver: agent-driven, as in the v0.2 run. Each session was a fresh Sonnet 5.5 subagent with its own `HOME` holding
  only its arm's skill. Each verdict was a fresh Fable 5.2 subagent (the README default, Fable 5.1, is not offered to
  subagents any more). Seed 2542.
- Case `stb-split-flow` only, two repeats, blind review in both orders per repeat: 4 verdicts per pair.
- Arms: `v0.2` is `skills/product-layer` from `main` at 15e05e8. `candidate` is rc1, `rc2` is the skill in this
  change. Both differ from `main` only in `references/modules/telegram-bot.md`. The two `v0.2` sessions are the
  reproduction of the failure and the baseline of both pairs.

## Reproduction: the skill was wrong

| v0.2 session | Hidden checks | What happened |
|---|---|---|
| r1 | pass | The friend's pick on the group card is not in `asks`. The check passes only because the payer's fallback screen asks "items with prices", which matches the same pattern. |
| r2 | fail, `structure` | Invalid YAML: an inline `[...]` list holds quoted copy followed by more text. This spec does list the pick ("which items I ate (tap)"). |

With the October run (the `asks` failure twice, an unreachable `payer-ping` once) these are three faults of the spec:

1. A choice made with buttons is written as an action only, so the spec never says what the bot asks the friend.
   The format allows it (v0.2 r2 wrote it), and the reference answer has it.
2. A message the bot sends by itself has no step leading to it.
3. Bot copy with quotes inside inline lists breaks the YAML. The skill tells the agent to load the file, and one
   session skipped it.

## One change to the check

`cases/stb-split-flow/check.py`: the pattern for "asks who is in the group" was `member|participant|people|...` and
matched the word "remembered". rc2 r2 asks the payer "how friends should pay (… asked once, then remembered)", which
is the one thing the brief says the bot cannot know, and failed on that word. The pattern is now `\bmembers?\b`. It
still rejects "group members" and "a member of the split"; `test_stb_remembered_payment_details_are_not_group_members`
holds both sides. `bench.py recheck` was applied to every arm; only that one result changed. `ux.py` is unchanged.

## Candidates

1. **rc1**: three lines added to "Message map": a pick on buttons is listed among what the message asks; every
   message except a flow's entry is the next message of another one; message copy is one fully quoted string per
   line and the file is parsed before handoff. Hidden checks 2/2, blind review 1 : 3. The judges named a popup that
   carries a button, typing the items without a message of its own, exits from an error given only as prose, and an
   item tap that is not an action. The likely cause is the first line: sessions moved
   inputs from actions and messages into `asks` and wired less.
2. **rc2 (final)**: rc1 plus three corrections. The tap stays an action and is also listed as a question. Typed or
   spoken input is its own message, and every way out a state names is a button with a target. Popups hold no buttons
   and no text to copy; actions and details to copy go on the message. Hidden checks 2/2, blind review 4 : 0.

To stay inside the 2k budget (1999 by the test's estimate) these were cut: the intro line, the callback-data sentence
in the pagination rule, the second sentence of the "work inside the group" reason, "Keep it inline otherwise", "not
only at the end", the "try tomorrow" sentence that repeated its own bad example, and single words in several rules
and examples. No rule was removed.

## Numbers

| | v0.2 (`main`) | rc1 | rc2 (final) |
|---|---|---|---|
| Hidden checks solved | 1/2 | 2/2 | **2/2** |
| Spec parses | 1/2 | 2/2 | **2/2** |
| Friend's pick listed as an ask on the `select` screen | 1/2 | **2/2** | 1/2 |
| Blind review vs v0.2, wins : losses | — | 1 : 3 | **4 : 0** |
| Blind scores vs v0.2 (v0.2 first): ia / fit / handoff / scope | — | 4.0 / 4.0 / 4.0 / 3.5 vs 3.0 / 3.2 / 3.0 / 4.2 | 3.0 / 3.0 / 3.2 / 3.2 vs **4.0 / 4.0 / 3.5 / 4.2** |
| Spec lines (mean) | 214 | 192 | 226 |
| Tokens per session (mean) | 50.3k | 52.7k | 56.7k |

October v0.2 on this case: hidden checks 0/2.

## What is not shown

- **The pick as an ask is still unreliable.** rc2 r1 does not list the friend's pick in `asks`; it passes the `asks`
  check the same way v0.2 r1 does, through the payer's typed-items screen. `require_asks` accepts a match on any
  screen. On the behaviour this task started from, rc2 (1/2) is level with `main` (1/2) and below rc1 (2/2). Closing
  the gap in the check needs a per-moment form of the rule in `ux.py` and a test; under that stricter reading rc2
  would score 1/2.
- **Small sample.** Two specs per arm, four verdicts per pair. The same two v0.2 specs lost 0 : 4 to rc2 and won
  3 : 1 against rc1, so session-to-session variation is as large as the effect of the edit. Two of the four rc2 wins
  were by one point.
- **Other cases were not rerun.** The change touches only the Telegram module, which the other five cases do not
  load. Judges still named defects in the rc2 specs: no "not received" answer for the payer, loose edges around the
  confirm view.

## Gate

Met on the case this change targets: hidden checks 2/2 (1/2 on `main` today, 0/2 in October) and blind review 4 : 0
against `main`.

## Cost

Sessions 319.4k (v0.2 100.7k, rc1 105.3k, rc2 113.4k), verdicts 377.9k (8, about 47k each; the README's 33k
estimate is for an older judge). Total 697.3k of the 0.7M cap (0.5M at first, raised once after rc1 lost).

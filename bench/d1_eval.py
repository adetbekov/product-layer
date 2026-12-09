"""d1 eval for product-check (JEB-2619): the same d1 requests sent to two models, quality at the shipped thresholds
and at thresholds re-tuned on this set, latency and cost.

    python bench/d1_eval.py capture                     # rebuild bench/d1/ (needs Chrome); the set is committed
    python bench/d1_eval.py run --out DIR --model OLD --model NEW [--workers 4]   # needs $LIQUID_AI_API_KEY
    python bench/d1_eval.py score --out DIR --model OLD --model NEW

The set is `bench/d1/set.jsonl` with screenshots in `bench/d1/looks/`. Two kinds of items:

- `step`: every d1 request of the JEB-2059 crowd run on check-shop (`results/2026-11-01-product-check-cdp`: 20
  personas on variants A and B). `capture` replays the 40 sessions' actions on the cdp engine and rebuilds each
  request as crowd.py sent it: persona, goal, recent actions, page, controls and screenshot. Haiku's think-aloud notes
  were not kept, so its steps show only the command in the recent actions. Label `ok`, from the fixture alone: the
  moves that take the persona towards the goal on this page (the missing "Add" buttons, then the cart link,
  Checkout, Continue once both fields are filled, Place order, done on "Order placed"). On the unfilled confirm form
  `text` (hand the step to a model that can type) and quit are both right. Escalating is never wrong, only dearer.
- `look`: `pc.py look --ask` on four check-visual screens. Labels: which controls a person can see (not the pale
  Pay button and not the off-screen Download ticket) and whether a control is on screen but missing from the tree
  (the canvas seat map).

`run` sends every item to every model, models interleaved, at most 4 requests at a time (Liquid is shared with
prod), and writes DIR/answers-<model>.jsonl with latency and cost. `score` routes each step answer through
`d1.route` as crowd.py does, averaged over 20 draws of the sampled choice, at the shipped thresholds and over a grid,
and writes DIR/report.md.
"""

import argparse
import csv
import hashlib
import itertools
import json
import os
import random
import statistics
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

BENCH = Path(__file__).resolve().parent
SCRIPTS = BENCH.parent / "skills" / "product-check" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import crowd  # noqa: E402
import d1  # noqa: E402

SET = BENCH / "d1"
SRC = BENCH / "results" / "2026-11-01-product-check-cdp"
PERSONAS = BENCH / "results" / "2026-10-31-product-check-v0.1" / "crowd" / "personas.json"
PORT = 8711  # the source run's fixture server: page URLs in the states stay the same
GOODS = ("Add Oat milk 1 L to cart", "Add Rye bread to cart")
SHIPPED = {"confident": d1.CONFIDENT, "band": d1.BAND}
DRAWS = 20
MAX_WORKERS = 4
MARGINS = [  # answer, which steps, question, field, filter, what d1.route does with the value
    ("done", "'Order placed' pages", "done", "noul", lambda i: i["page"] == "done", "> 0.8: done"),
    ("done", "other pages", "done", "noul", lambda i: i["page"] != "done", "< 0.2: go on"),
    ("quit", "unfilled confirm form", "quit", "noul", lambda i: "text" in i["ok"], "0.2-0.8: unsure, escalate"),
    ("quit", "other pages", "quit", "noul", lambda i: "text" not in i["ok"], "< 0.2: go on"),
    ("op confidence", "all", "op", "confidence", lambda i: True, "< 0.5: escalate"),
    ("click confidence", "all", "click", "confidence", lambda i: True, "< 0.5: escalate"),
    ("confusion score", "all", "confusion", "score", lambda i: True, ">= 2.5: Sonnet"),
    ("unlisted", "all (no canvas in check-shop)", "unlisted", "noul", lambda i: True, "> 0.8: escalate"),
]


def pc(env, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / "pc.py"), *args], env=env, capture_output=True, text=True,
                          check=False, timeout=180)


def session_env(run, name):
    env = {**os.environ, "PC_RUN": str(run), "PC_SESSION": f"d1eval-{name}".lower(), "PC_ENGINE": "cdp",
           "PC_LOOK": "1"}
    env.pop("PC_BUDGET", None)
    return env


def keep_look(raw):
    name = f"looks/{hashlib.sha256(raw).hexdigest()[:12]}.jpg"
    (SET / name).write_bytes(raw)
    return name


def label(url, snap, added, filled):
    """Right moves on this page for the check-shop goal (oat milk and rye bread, saved address and card)."""
    page = urlparse(url).fragment.strip("/") or "catalog"
    if "Order placed" in snap:
        return page, ["done"]
    if page == "catalog":
        missing = [f"click:{g}" for g in GOODS if g not in added]
        return page, missing or [f"click:{c['name']}" for c in d1.controls(snap) if c["name"].startswith("Cart (")]
    if page == "confirm":
        return page, ["click:Continue"] if filled >= {"Email", "Password"} else ["text", "quit"]
    return page, {"cart": ["click:Checkout"], "checkout": ["click:Place order"],
                  "delivery-terms": ["go-back"]}.get(page, [])


def replay(name, cmds, asks, persona, flow, tmp):
    """Replay one source session; returns a step item for each step where the source run asked d1."""
    variant = name.split("-")[0]
    run = tmp / name
    env = session_env(run, name)
    flags = (["--mobile"] if persona["device"]["type"] == "mobile" else []) + (
        ["--slow"] if persona["device"]["network"] == "slow" else [])
    url = f"http://127.0.0.1:{PORT}/check-shop/" + ("?variant=b" if variant == "B" else "")
    res = pc(env, "open", url, *flags)
    if res.returncode:
        raise RuntimeError(f"{name}: open failed: {res.stderr[-300:]}")
    items, added, filled = [], set(), set()
    try:
        for step in range(1, len(cmds) + 2):
            snap, url, changed, image, log = crowd.page_now(run)
            names = {c["ref"]: c["name"] for c in d1.controls(snap)}
            src = asks.get(step)
            if src:  # the request crowd.d1_step built at this step
                used = sum(1 for e in log if e.get("i") and e.get("ok"))
                state = d1.state(persona, persona.get("goal") or flow["goal"], flow.get("facts", []),
                                 crowd.memory(log), snap, url, used, persona["patience"]["steps"])
                questions, clicks, types = d1.policy(snap, with_image=image is not None)
                page, ok = label(url, snap, added, filled)
                items.append({"id": f"{name}-{step}", "kind": "step", "page": page, "ok": ok, "state": state,
                              "questions": questions, "image": image and keep_look(image), "changed": changed,
                              "clicks": clicks, "types": types,
                              "source": {"tier": src["tier"], "decision": src["decision"]}})
            if step > len(cmds):
                break
            cmd = cmds[step - 1].split(" ", 2)
            if src and src["tier"] == "d1" and src["decision"].get("ref") not in (None, cmd[1]):
                raise RuntimeError(f"{name}-{step}: source decision {src['decision']} but command {cmd}")
            if len(cmd) > 1 and cmd[1] not in names:
                raise RuntimeError(f"{name}-{step}: {cmd[1]} is not on the replayed page")
            target = names.get(cmd[1], "") if len(cmd) > 1 else ""
            if cmd[0] == "click" and target in GOODS:
                added.add(target)
            if cmd[0] == "fill":
                filled.add(target)
            note = f"(d1) {src['decision']['action']} {src['decision'].get('name') or ''}".strip() if (
                src and src["tier"] == "d1") else ""
            pc(env, "do", "--tier", src["tier"] if src else "haiku", "--note", note, "--", *cmd)
    finally:
        pc(env, "close")
    return items


def looks(tmp):
    """check-visual screens as `pc.py look --ask` sees them, with visibility labels from the planted bugs."""
    run = tmp / "visual"
    env = session_env(run, "visual")
    base = f"http://127.0.0.1:{PORT}/check-visual/"
    hidden = {"Pay 3 200 ₸", "Download ticket"}  # pale grey on grey; placed right of the screen
    items = []

    def take(screen, unlisted):
        snap, _, _, image, _ = crowd.page_now(run)
        cs = d1.controls(snap)[:d1.MAX_TARGETS]
        labels = {f"seen_{c['ref']}": int(c["name"] not in hidden) for c in cs[:10]
                  if not (screen == "seats" and c["name"] == "Continue")}  # disabled until a seat is picked
        items.append({"id": f"visual-{screen}", "kind": "look", "page": screen, "state": None,
                      "questions": d1.vision(cs, each=True), "image": keep_look(image),
                      "names": {c["ref"]: c["name"] for c in cs}, "labels": {**labels, "unlisted": unlisted}})
        return {c["name"]: c["ref"] for c in cs}

    try:
        pc(env, "open", base)
        refs = take("times", 0)
        pc(env, "do", "--", "click", refs["14:30"])
        take("seats", 1)  # the seat map is a canvas: seats are on screen, not in the tree
        pc(env, "open", base + "#/pay")  # same tab: the time stays, no seat can be picked by ref
        refs = take("pay", 0)
        pc(env, "do", "--", "click", refs["Pay 3 200 ₸"])
        take("done", 0)
    finally:
        pc(env, "close")
    return items


def capture(args):
    steps = {}
    with open(SRC / "engines" / "steps.tsv") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["engine"] == "cdp" and row["command"] != "open":
                steps.setdefault(row["run"], []).append((int(row["step"]), row["command"]))
    asks = {}
    for r in crowd.read_jsonl(SRC / "crowd-cdp" / "d1-decisions.jsonl"):
        asks.setdefault(r["run"], {})[r["step"]] = r
    personas = {p["id"]: p for p in json.loads(PERSONAS.read_text())}
    flow = json.loads((BENCH / "cases" / "check-shop" / "flow.json").read_text())
    (SET / "looks").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="d1eval-") as tmp:
        root = Path(tmp)
        for case in ("check-shop", "check-visual"):
            (root / case).symlink_to(BENCH / "cases" / case / "fixture")
        srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"], cwd=root,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            with ThreadPoolExecutor(args.workers) as pool:
                done = pool.map(lambda n: replay(n, [c for _, c in sorted(steps[n])], asks[n],
                                                 personas[n.split("-", 1)[1]], flow, root), sorted(asks))
                items = [i for group in done for i in group]
            items += looks(root)
        finally:
            srv.terminate()
    with open(SET / "set.jsonl", "w") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    used = {i["image"] for i in items if i["image"]}
    for stale in (SET / "looks").glob("*.jpg"):
        if f"looks/{stale.name}" not in used:
            stale.unlink()
    print(f"{len(items)} items ({sum(i['kind'] == 'step' for i in items)} steps), {len(used)} screenshots")


def load_set():
    return crowd.read_jsonl(SET / "set.jsonl")


def run(args):
    items = load_set()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    have = {m: {r["id"] for r in crowd.read_jsonl(out / f"answers-{m}.jsonl") if r["answers"]} for m in args.model}
    todo = [(i, m) for i in items for m in args.model if i["id"] not in have[m]]
    random.Random(0).shuffle(todo)  # both models meet the same load and the same minutes

    def ask(job):
        item, model = job
        image = (SET / item["image"]).read_bytes() if item["image"] else None
        t = time.time()
        try:
            answers, usage = d1.ask(item["state"], item["questions"], images=[image] if image else (), model=model)
            error = None
        except Exception as e:  # a failure is recorded, never scored as an answer
            answers, usage, error = None, {}, str(e)[:200]
        return model, {"id": item["id"], "ms": round((time.time() - t) * 1000), "answers": answers,
                       "input_tokens": usage.get("input_tokens"), "cost_usd": usage.get("cost"), "error": error}

    with ThreadPoolExecutor(min(args.workers, MAX_WORKERS)) as pool:
        for model, row in pool.map(ask, todo):
            with open(out / f"answers-{model}.jsonl", "a") as f:
                f.write(json.dumps(row) + "\n")
    print(f"{len(todo)} requests")


def decide(item, answers, confident, band, seed):
    """One routed step at these thresholds: a d1 move ("click:Name", "done", ...) or "escalate"."""
    d1.CONFIDENT, d1.BAND = confident, band
    try:
        tier, dec = d1.route(answers, item["clicks"], item["types"], last_changed=item["changed"],
                             rng=random.Random(seed))
    finally:
        d1.CONFIDENT, d1.BAND = SHIPPED["confident"], SHIPPED["band"]
    if tier != "d1":
        return "escalate"
    names = {c["ref"]: c["name"] for c in item["clicks"]}
    return f"click:{names[dec['ref']]}" if dec["action"] == "click" else dec["action"]


def quality(items, answers, confident, band, draws=DRAWS):
    """Shares of step items over draws; d1 right + d1 wrong + escalated without need + needed escalations = 1."""
    n = moves = wrong = needed = 0
    for item in items:
        ans = answers.get(item["id"])
        if item["kind"] != "step" or not ans:
            continue
        n += 1
        for k in range(draws):
            move = decide(item, ans, confident, band, f"{item['id']}-{k}")
            if move == "escalate":
                needed += "text" in item["ok"]
            else:
                moves += 1
                wrong += move not in item["ok"]
    total = n * draws or 1
    return {"n": n, "d1": moves / total, "wrong": wrong / total, "right": (moves - wrong + needed) / total,
            "needless": (total - moves - needed) / total}


def tune(items, answers, old):
    """Thresholds nearest the shipped ones at which the new model is no worse than `old` (the old model at the
    shipped thresholds): no more wrong d1 moves and at least as many d1 moves. If none, the most d1 moves without
    more wrong ones; if no setting is that safe, the one with the fewest wrong moves."""
    scored = []
    for confident, lo, hi in itertools.product([x / 20 for x in range(6, 15)], [x / 20 for x in range(1, 8)],
                                               [x / 20 for x in range(12, 20)]):
        q = quality(items, answers, confident, (lo, hi))
        dist = abs(confident - SHIPPED["confident"]) + abs(lo - SHIPPED["band"][0]) + abs(hi - SHIPPED["band"][1])
        scored.append((q, round(dist, 2), {"confident": confident, "band": (lo, hi)}))
    safe = [s for s in scored if s[0]["wrong"] <= old["wrong"] + 1e-9]
    if not safe:  # no setting is as safe as the old model: the safest one
        return min(scored, key=lambda s: (s[0]["wrong"], -s[0]["d1"], s[1]))[2]
    same = [s for s in safe if s[0]["d1"] >= old["d1"] - 1e-9]
    return (min(same, key=lambda s: s[1]) if same else max(safe, key=lambda s: (s[0]["d1"], -s[1])))[2]


def looks_table(items, answers):
    """Per look screen: hidden controls flagged (seen p < 0.5, as pc.py prints them), false alarms, unlisted p."""
    rows = []
    for item in [i for i in items if i["kind"] == "look"]:
        ans = answers.get(item["id"])
        if not ans:
            continue
        seen = {k: v for k, v in item["labels"].items() if k.startswith("seen_")}
        caught = sum(ans[k]["noul"] < 0.5 for k, v in seen.items() if v == 0)
        alarms = sum(ans[k]["noul"] < 0.5 for k, v in seen.items() if v == 1)
        hidden_p = ", ".join(f"{item['names'][k[5:]]} {ans[k]['noul']:.2f}" for k, v in seen.items() if v == 0)
        rows.append((item["page"], f"{caught} / {sum(v == 0 for v in seen.values())}",
                     f"{alarms} / {sum(v == 1 for v in seen.values())}", hidden_p or "-",
                     f"{ans['unlisted']['noul']:.2f} ({'yes' if item['labels']['unlisted'] else 'no'})"))
    return rows


def latency(rows):
    ms = sorted(r["ms"] for r in rows if not r["error"])
    if not ms:
        return {}
    cost = [r["cost_usd"] for r in rows if r["cost_usd"] is not None]
    return {"p50": ms[len(ms) // 2] / 1000, "p95": ms[min(len(ms) - 1, int(0.95 * len(ms)))] / 1000,
            "errors": sum(bool(r["error"]) for r in rows), "usd_1k": 1000 * statistics.mean(cost) if cost else None}


def score(args):
    items, out = load_set(), Path(args.out)
    rows = {m: crowd.read_jsonl(out / f"answers-{m}.jsonl") for m in args.model}
    answers = {m: {r["id"]: r["answers"] for r in rows[m] if r["answers"]} for m in args.model}
    old, new = args.model[0], args.model[-1]
    base = quality(items, answers[old], **SHIPPED)
    tuned = tune(items, answers[new], base)
    lines = [f"# d1 eval: {old} against {new} on product-check decisions", "",
             f"Set: `bench/d1/set.jsonl`, {base['n']} crowd steps (check-shop, 40 sessions) and "
             f"{sum(i['kind'] == 'look' for i in items)} look screens (check-visual). Step quality is averaged over "
             f"{DRAWS} draws of the sampled choice.", "",
             "| Model | Thresholds (confident, band) | d1 decides | d1 wrong | Right route | Escalated, not needed |"
             " p50 / p95 s | $ per 1k requests | Failed requests |",
             "|---|---|---|---|---|---|---|---|---|"]
    settings = [(m, SHIPPED, "shipped") for m in args.model] + [(new, tuned, "re-tuned")]
    for model, th, kind in settings:
        q, lat = quality(items, answers[model], **th), latency(rows[model])
        lines.append(f"| {model} | {kind}: {th['confident']:.2f}, ({th['band'][0]:.2f}, {th['band'][1]:.2f}) | "
                     f"{q['d1']:.1%} | {q['wrong']:.1%} | {q['right']:.1%} | {q['needless']:.1%} | "
                     f"{lat.get('p50', 0):.2f} / {lat.get('p95', 0):.2f} | {lat.get('usd_1k') or 0:.3f} | "
                     f"{lat.get('errors', 0)} |")
    spent = sum(r["cost_usd"] or 0 for m in args.model for r in rows[m])
    lines += ["", f"Re-tuned: the thresholds nearest the shipped ones at which {new} is no worse than {old} at the "
              "shipped ones (no more wrong d1 moves, at least as many d1 moves); the same values mean no change is "
              f"needed. Latency: wall time of one request, {MAX_WORKERS} at a time, models interleaved. "
              f"This run cost ${spent:.4f}.", "",
              "Where the answers sit against the thresholds, same states (median [min, max]):", "",
              "| Answer | Items | Threshold in d1.route | " + " | ".join(args.model) + " |",
              "|---|---|---|" + "---|" * len(args.model)]
    for what, which, q, field, keep, rule in MARGINS:
        sub = [i for i in items if i["kind"] == "step" and keep(i)]
        cells = []
        for m in args.model:
            vals = sorted(answers[m][i["id"]][q][field] for i in sub if q in answers[m].get(i["id"], {}))
            cells.append(f"{statistics.median(vals):.2f} [{vals[0]:.2f}, {vals[-1]:.2f}]")
        lines.append(f"| {what} | {which}: {len(sub)} | {rule} | " + " | ".join(cells) + " |")
    lines += ["", "Step quality by page at the shipped thresholds (d1 decides / d1 wrong):", "",
              "| Page | n | " + " | ".join(args.model) + " |", "|---|---|" + "---|" * len(args.model)]
    pages = sorted({i["page"] for i in items if i["kind"] == "step"})
    for page in pages:
        sub = [i for i in items if i.get("page") == page and i["kind"] == "step"]
        cells = []
        for m in args.model:
            q = quality(sub, answers[m], **SHIPPED)
            cells.append(f"{q['d1']:.0%} / {q['wrong']:.1%}")
        lines.append(f"| {page} | {len(sub)} | " + " | ".join(cells) + " |")
    lines += ["", "Look screens (`pc.py look --ask`): hidden controls flagged at seen p < 0.5, false alarms, "
              "and p of a control on screen but missing from the tree:", "",
              "| Model | Screen | Hidden flagged | Visible flagged | Hidden controls, seen p | Unlisted p (truth) |",
              "|---|---|---|---|---|---|"]
    for m in args.model:
        for row in looks_table(items, answers[m]):
            lines.append(f"| {m} | " + " | ".join(row) + " |")
    (out / "report.md").write_text("\n".join(lines) + "\n")
    (out / "tuned.json").write_text(json.dumps({"model": new, **tuned, "old_at_shipped": base}, indent=1))
    print("\n".join(lines))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("capture")
    c.add_argument("--workers", type=int, default=4)
    for name in ("run", "score"):
        s = sub.add_parser(name)
        s.add_argument("--out", required=True)
        s.add_argument("--model", action="append", required=True, help="first the current model, last the new one")
        if name == "run":
            s.add_argument("--workers", type=int, default=MAX_WORKERS)
    a = ap.parse_args(argv)
    {"capture": capture, "run": run, "score": score}[a.cmd](a)


if __name__ == "__main__":
    main()

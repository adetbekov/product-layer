"""Tests for the d1 model eval (d1_eval.py): the committed set and the scoring, no network."""

from collections import Counter

import d1_eval

SNAP = '- link "Cart (2)" [ref=e7]\n- button "Add Oat milk 1 L to cart" [ref=e14]\n- button "Checkout" [ref=e51]'
URL = "http://127.0.0.1:8711/check-shop/?variant=b"


def test_set_is_complete_and_labelled():
    items = d1_eval.load_set()
    assert Counter(i["kind"] for i in items) == {"step": 242, "look": 4}
    assert len({i["id"] for i in items}) == len(items)
    for i in items:
        assert (d1_eval.SET / i["image"]).exists() and i["questions"]
        if i["kind"] == "step":
            assert i["ok"]
        else:
            assert set(i["labels"].values()) <= {0, 1} and set(i["labels"]) <= set(i["questions"])


def test_labels_follow_the_page():
    goods = set(d1_eval.GOODS)
    assert d1_eval.label(URL, SNAP, set(), set()) == ("catalog", [f"click:{g}" for g in d1_eval.GOODS])
    assert d1_eval.label(URL, SNAP, goods, set()) == ("catalog", ["click:Cart (2)"])
    assert d1_eval.label(URL + "#/confirm", "", goods, {"Email"}) == ("confirm", ["text", "quit"])
    assert d1_eval.label(URL + "#/confirm", "", goods, {"Email", "Password"}) == ("confirm", ["click:Continue"])
    assert d1_eval.label(URL + "#/done", "- heading \"Order placed\"", goods, set())[1] == ["done"]


def answers(click="e51", op_conf=0.95, quit_=0.01):
    return {"op": {"choice": "click", "confidence": op_conf, "probabilities": {"click": 1.0}},
            "click": {"choice": click, "confidence": 0.9, "probabilities": {click: 1.0}},
            "done": {"noul": 0.01}, "quit": {"noul": quit_}, "confusion": {"score": 0.1}, "why": {"choice": "none"}}


def test_quality_counts_right_wrong_and_escalations():
    _, clicks, types = d1_eval.d1.policy(SNAP)
    item = {"id": "x", "kind": "step", "ok": ["click:Checkout"], "changed": True, "clicks": clicks, "types": types}
    confirm = {**item, "id": "y", "ok": ["text", "quit"]}
    q = d1_eval.quality([item, confirm], {"x": answers(), "y": answers(op_conf=0.3)}, **d1_eval.SHIPPED)
    assert q == {"n": 2, "d1": 0.5, "wrong": 0.0, "right": 1.0, "needless": 0.0}
    q = d1_eval.quality([item], {"x": answers(click="e7")}, **d1_eval.SHIPPED)
    assert q["wrong"] == 1.0
    assert d1_eval.quality([item], {"x": answers(quit_=0.5)}, **d1_eval.SHIPPED)["needless"] == 1.0
    assert d1_eval.quality([item], {"x": answers(quit_=0.5)}, 0.5, (0.6, 0.8))["d1"] == 1.0
    assert d1_eval.d1.BAND == (0.2, 0.8)  # scoring leaves the shipped thresholds in place

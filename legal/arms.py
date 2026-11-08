"""One-factor arm registry. A ready arm changes exactly one field vs its parent."""

from __future__ import annotations

FACTORS = ("chunk", "prefix", "retriever", "stem", "route", "rerank", "query", "assemble", "expand", "fallback")

REFERENCE = {
    "chunk": {"kind": "fixed", "size": 500, "overlap": 0},
    "prefix": "none",
    "retriever": "bm25",
    "stem": "snowball",
    "route": "none",
    "rerank": "none",
    "query": "raw",
    "assemble": "topk",
    "expand": "none",
    "fallback": "off",
}


def _arm(parent: str, factor: str, status: str, target_fc: list[str], scope: str, **changes) -> dict:
    base = dict(REFERENCE)
    base.update(
        {
            "parent": parent,
            "factor": factor,
            "status": status,
            "target_fc": target_fc,
            "scope": scope,
        }
    )
    base.update(changes)
    return base


ARMS: dict[str, dict] = {
    "reference": {
        **REFERENCE,
        "parent": None,
        "factor": None,
        "status": "ready",
        "target_fc": [],
        "scope": "both",
    },
    "B1-1000": _arm("reference", "chunk", "ready", ["FC4", "FC9"], "both", chunk={"kind": "fixed", "size": 1000, "overlap": 0}),
    "B1-2000": _arm("reference", "chunk", "ready", ["FC4", "FC9"], "both", chunk={"kind": "fixed", "size": 2000, "overlap": 0}),
    "B2-500": _arm("reference", "chunk", "ready", ["FC4"], "both", chunk={"kind": "recursive", "size": 500, "overlap": 0}),
    "B3-2000": _arm("reference", "chunk", "ready", ["FC4", "FC2"], "both", chunk={"kind": "clause", "size": 2000, "overlap": 0}),
    "C1-path": _arm("reference", "prefix", "ready", ["FC1", "FC2"], "both", prefix="both"),
    # D6-route: one document, full query inside it. D6-short: same route, query is
    # only the text after ";". The old D6-doc1 folder is the short variant; kept
    # as held so historical paths stay readable and the registry stays one-factor.
    "D6-route": _arm("reference", "route", "ready", ["FC1"], "both", route="doc1"),
    "D6-short": _arm(
        "D6-route",
        "query",
        "ready",
        ["FC1", "FC2"],
        "both",
        route="doc1",
        query="short",
    ),
    "D6-doc1": _arm(
        "D6-route",
        "query",
        "held",
        ["FC1", "FC2"],
        "both",
        route="doc1",
        query="short",
    ),
    "D3-e5": _arm("reference", "retriever", "ready", ["FC2"], "both", retriever="dense-e5"),
    "D4-rrf": _arm("reference", "retriever", "ready", ["FC2"], "both", retriever="hybrid-e5"),
    "D2-raw": _arm("reference", "stem", "ready", ["FC7"], "ru", stem="raw"),
    "D2-lemma": _arm("reference", "stem", "ready", ["FC7"], "ru", stem="lemma"),
    # Wave 2: enabled when reference class counts still show the target class.
    # Reference EN shared-index val80: FC4=25, FC2=24, FC5=8, FC6=6, FC9=15, FC3=0.
    "D5-minilm": _arm("reference", "rerank", "ready", ["FC3", "FC2"], "en", rerank="minilm"),
    "E2-template": _arm("reference", "query", "ready", ["FC2", "FC6"], "both", query="template"),
    "F1-xref": _arm("reference", "expand", "ready", ["FC5", "FC6"], "both", expand="xref1"),
    "G3-mmr": _arm("reference", "assemble", "ready", ["FC3", "FC9"], "both", assemble="mmr"),
    "B4-sent": _arm("reference", "chunk", "ready", ["FC9"], "both", chunk={"kind": "sentence", "size": 3, "overlap": 0}),
    "B5-parent": _arm("reference", "chunk", "ready", ["FC4"], "both", chunk={"kind": "parent", "size": 500, "overlap": 0}),
    "B6-semantic": _arm("reference", "chunk", "ready", ["FC4"], "both", chunk={"kind": "semantic", "size": 500, "overlap": 0}),
    "G2-budget": _arm("reference", "assemble", "ready", ["FC9"], "both", assemble="budget"),
    "G4-trim": _arm("reference", "assemble", "ready", ["FC9"], "both", assemble="trim"),
    "D6-route-twinA": _arm(
        "D6-route",
        "query",
        "ready",
        ["FC1"],
        "both",
        route="doc1",
        query="no-hint",
        route_fallback_threshold=0.5,
    ),
    "D6-route-twinB": _arm(
        "D6-route",
        "route",
        "ready",
        ["FC1"],
        "both",
        route="doc1-body",
        route_fallback_threshold=0.5,
    ),
    "D6-short-twinA": _arm(
        "D6-short",
        "query",
        "ready",
        ["FC1", "FC2"],
        "both",
        route="doc1",
        query="no-hint",
        route_fallback_threshold=0.5,
    ),
    "D6-short-twinB": _arm(
        "D6-short",
        "route",
        "ready",
        ["FC1", "FC2"],
        "both",
        route="doc1-body",
        query="short",
        route_fallback_threshold=0.5,
    ),
    "D6-route-twinB-fb": _arm(
        "D6-route-twinB",
        "fallback",
        "ready",
        ["FC1"],
        "both",
        route="doc1-body",
        fallback="on",
        route_fallback_threshold=3.578,
    ),
    "D6-short-twinB-fb": _arm(
        "D6-short-twinB",
        "fallback",
        "ready",
        ["FC1", "FC2"],
        "both",
        route="doc1-body",
        query="short",
        fallback="on",
        route_fallback_threshold=3.578,
    ),
    "C1-path-twinB": _arm(
        "C1-path",
        "prefix",
        "ready",
        ["FC1", "FC2"],
        "both",
        prefix="path",
    ),
    # s09 exploration: one-factor compositions on the honest body-route + fb stack.
    # Each copies twinB-fb fields and changes exactly one FACTOR vs D6-short-twinB-fb
    # (or D6-route-twinB-fb for E2, which replaces query).
    "D3-e5-twinB-fb": _arm(
        "D6-short-twinB-fb",
        "retriever",
        "ready",
        ["FC2"],
        "both",
        route="doc1-body",
        query="short",
        fallback="on",
        route_fallback_threshold=3.578,
        retriever="dense-e5",
    ),
    "D4-rrf-twinB-fb": _arm(
        "D6-short-twinB-fb",
        "retriever",
        "ready",
        ["FC2"],
        "both",
        route="doc1-body",
        query="short",
        fallback="on",
        route_fallback_threshold=3.578,
        retriever="hybrid-e5",
    ),
    "D5-minilm-twinB-fb": _arm(
        "D6-short-twinB-fb",
        "rerank",
        "ready",
        ["FC3", "FC2"],
        "en",
        route="doc1-body",
        query="short",
        fallback="on",
        route_fallback_threshold=3.578,
        rerank="minilm",
    ),
    "B3-2000-twinB-fb": _arm(
        "D6-short-twinB-fb",
        "chunk",
        "ready",
        ["FC4", "FC2"],
        "both",
        route="doc1-body",
        query="short",
        fallback="on",
        route_fallback_threshold=3.578,
        chunk={"kind": "clause", "size": 2000, "overlap": 0},
    ),
    "B4-sent-twinB-fb": _arm(
        "D6-short-twinB-fb",
        "chunk",
        "ready",
        ["FC9"],
        "both",
        route="doc1-body",
        query="short",
        fallback="on",
        route_fallback_threshold=3.578,
        chunk={"kind": "sentence", "size": 3, "overlap": 0},
    ),
    "B5-parent-twinB-fb": _arm(
        "D6-short-twinB-fb",
        "chunk",
        "ready",
        ["FC4"],
        "both",
        route="doc1-body",
        query="short",
        fallback="on",
        route_fallback_threshold=3.578,
        chunk={"kind": "parent", "size": 500, "overlap": 0},
    ),
    "G3-mmr-twinB-fb": _arm(
        "D6-short-twinB-fb",
        "assemble",
        "ready",
        ["FC3", "FC9"],
        "both",
        route="doc1-body",
        query="short",
        fallback="on",
        route_fallback_threshold=3.578,
        assemble="mmr",
    ),
    "F1-xref-twinB-fb": _arm(
        "D6-short-twinB-fb",
        "expand",
        "ready",
        ["FC5", "FC6"],
        "both",
        route="doc1-body",
        query="short",
        fallback="on",
        route_fallback_threshold=3.578,
        expand="xref1",
    ),
    "E2-template-twinB-fb": _arm(
        "D6-route-twinB-fb",
        "query",
        "ready",
        ["FC2", "FC6"],
        "both",
        route="doc1-body",
        fallback="on",
        route_fallback_threshold=3.578,
        query="template",
    ),
}



def changed_factors(arm: dict, parent: dict) -> list[str]:
    return [name for name in FACTORS if arm[name] != parent[name]]


def validate_arms(arms: dict[str, dict] | None = None) -> None:
    arms = ARMS if arms is None else arms
    for name, arm in arms.items():
        if name == "reference":
            continue
        parent = arms[arm["parent"]]
        changed = changed_factors(arm, parent)
        if changed != [arm["factor"]]:
            raise ValueError(f"{name} changes {changed}, declared factor {arm['factor']!r}")

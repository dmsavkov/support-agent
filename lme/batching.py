"""Batched judge/answerer packing, item ledger, and pass invariants (s06)."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from lme.judge_prompts import JUDGE_PROMPT_V, get_anscheck_prompt

ALLOWED_JUDGE_SIZES = {0, 4, 8, 16}
ALLOWED_READ_SIZES = {0, 4, 8, 16}
LEDGER_SCHEMA = "item-v1"
BATCH_HEADER = (
    "Grade each item on its own.\n"
    "Reply with EXACTLY one line per Item block below, and no other text.\n"
    "Each line MUST be: <item-id> yes   OR   <item-id> no\n"
    "Use the exact item id from the Item line (example: 3d86fd0a yes).\n"
    "Do not reply with bare yes/no. Do not add numbering, bullets, or commentary.\n"
)
READ_BATCH_HEADER = (
    "Answer each item on its own using only that item's records.\n"
    "Reply with EXACTLY one block per Item id below, and no other text.\n"
    "Each block MUST start with a line: Item <item-id>\n"
    "Then exactly:\n"
    "ANSWER: <short answer>\n"
    "EVIDENCE: <comma-separated record ids or none>\n"
    "Use the exact item id from the Item line. Do not merge answers across items.\n"
)
_THINK = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_LINE = re.compile(r"^(\S+)\s+(yes|no)$", re.IGNORECASE)
_READ_ITEM = re.compile(r"(?mi)^Item\s+(\S+)\s*$")
_READ_ANSWER = re.compile(r"(?is)ANSWER:\s*(.*?)(?:\n\s*EVIDENCE:|$)")
_READ_EVIDENCE = re.compile(r"(?is)EVIDENCE:\s*(.*?)(?=\n\s*Item\s+\S+\s*$|\Z)")


class BatchError(ValueError):
    pass


@dataclass(frozen=True)
class JudgeItem:
    item_id: str
    question_type: str
    question: str
    gold: str
    answer: str
    abstention: bool = False
    is_guard: bool = False
    expect: str | None = None  # "yes" | "no" for guards


@dataclass(frozen=True)
class ReadItem:
    item_id: str
    user_prompt: str
    saved_answer: str = ""
    system_prompt: str = ""


@dataclass
class BatchSpec:
    batch_index: int
    items: list[JudgeItem]  # study + guards in Item-block order
    study_ids: list[str]
    prompt: str
    positions: dict[str, int]  # item_id → Item-block index


@dataclass
class ReadBatchSpec:
    batch_index: int
    items: list[ReadItem]
    study_ids: list[str]
    prompt: str
    positions: dict[str, int]


@dataclass
class ParseResult:
    labels: dict[str, bool]
    raw_lines: list[str]


@dataclass
class ReadParseResult:
    answers: dict[str, str]
    evidence: dict[str, str]
    raw_blocks: dict[str, str]


@dataclass
class PassInvariants:
    ids_in: list[str]
    ids_out: list[str]
    exclusions: list[str] = field(default_factory=list)
    ledger_hits: int = 0
    ledger_hits_expected: int = 0
    ok: bool = True
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "ids_in": self.ids_in,
            "ids_out": self.ids_out,
            "exclusions": self.exclusions,
            "ledger_hits": self.ledger_hits,
            "ledger_hits_expected": self.ledger_hits_expected,
            "ok": self.ok,
            "errors": self.errors,
        }


def validate_batch_size(size: int) -> int:
    n = int(size)
    if n not in ALLOWED_JUDGE_SIZES:
        raise BatchError(f"batch.judge must be one of {sorted(ALLOWED_JUDGE_SIZES)}, got {n}")
    return n


def validate_read_batch_size(size: int) -> int:
    n = int(size)
    if n not in ALLOWED_READ_SIZES:
        raise BatchError(f"batch.read must be one of {sorted(ALLOWED_READ_SIZES)}, got {n}")
    return n


def ledger_blob(
    *,
    role: str,
    model: str,
    prompt_version: str,
    question_type: str,
    abstention: bool,
    question: str,
    gold: str,
    answer: str,
) -> dict:
    return {
        "schema": LEDGER_SCHEMA,
        "role": role,
        "model": model,
        "prompt_version": prompt_version,
        "question_type": question_type,
        "abstention": bool(abstention),
        "question": question,
        "gold": gold,
        "answer": answer,
    }


def ledger_digest(blob: dict) -> str:
    raw = json.dumps(blob, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def ledger_path(root: Path, *, setting: str, role: str, digest: str) -> Path:
    return root / "cache" / "items" / setting / "v1" / role / f"{digest}.json"


class ItemLedger:
    """Per-item content-keyed store. Separate from the transport cache."""

    def __init__(self, root: Path, *, setting: str) -> None:
        self.root = root
        self.setting = setting
        self.hits = 0
        self.writes = 0
        self.misses = 0

    def path_for(self, blob: dict) -> Path:
        return ledger_path(self.root, setting=self.setting, role=str(blob["role"]), digest=ledger_digest(blob))

    def get(self, blob: dict) -> dict | None:
        path = self.path_for(blob)
        if not path.exists():
            self.misses += 1
            return None
        self.hits += 1
        return json.loads(path.read_text(encoding="utf-8"))

    def put(self, blob: dict, *, label: bool, model: str, raw: str) -> Path:
        path = self.path_for(blob)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "blob": blob,
            "label": bool(label),
            "model": model,
            "raw": raw,
        }
        path.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
        self.writes += 1
        return path


def _official_body(item: JudgeItem) -> str:
    return get_anscheck_prompt(
        item.question_type,
        item.question,
        item.gold,
        item.answer,
        abstention=item.abstention,
    )


def place_guards(study: list[JudgeItem], guards: list[JudgeItem], batch_index: int) -> list[JudgeItem]:
    """Even batch: guard-yes first, guard-no last. Odd: swapped."""
    if not guards:
        return list(study)
    by_id = {g.item_id: g for g in guards}
    yes = by_id["guard-yes"]
    no = by_id["guard-no"]
    if batch_index % 2 == 0:
        return [yes, *study, no]
    return [no, *study, yes]


def pack_judge_batch(
    study: list[JudgeItem],
    *,
    batch_index: int,
    guards: list[JudgeItem] | None = None,
) -> BatchSpec:
    if not study:
        raise BatchError("empty study batch")
    ordered = place_guards(study, list(guards or []), batch_index)
    positions = {it.item_id: i for i, it in enumerate(ordered)}
    blocks = [f"Item {it.item_id}\n{_official_body(it)}" for it in ordered]
    prompt = BATCH_HEADER + "\n\n".join(blocks)
    return BatchSpec(
        batch_index=batch_index,
        items=ordered,
        study_ids=[it.item_id for it in study],
        prompt=prompt,
        positions=positions,
    )


def pack_read_batch(study: list[ReadItem], *, batch_index: int) -> ReadBatchSpec:
    if not study:
        raise BatchError("empty read batch")
    positions = {it.item_id: i for i, it in enumerate(study)}
    blocks = [f"Item {it.item_id}\n{it.user_prompt.strip()}" for it in study]
    prompt = READ_BATCH_HEADER + "\n\n".join(blocks)
    return ReadBatchSpec(
        batch_index=batch_index,
        items=list(study),
        study_ids=[it.item_id for it in study],
        prompt=prompt,
        positions=positions,
    )


def parse_read_batch_reply(text: str, expected_ids: list[str]) -> ReadParseResult:
    cleaned = _THINK.sub("", text or "", count=1).strip()
    if not cleaned:
        raise BatchError("empty read batch reply")
    starts = list(_READ_ITEM.finditer(cleaned))
    if not starts:
        raise BatchError("no Item <id> headers in read batch reply")
    answers: dict[str, str] = {}
    evidence: dict[str, str] = {}
    raw_blocks: dict[str, str] = {}
    for i, m in enumerate(starts):
        item_id = m.group(1)
        if item_id in answers:
            raise BatchError(f"duplicate id in read reply: {item_id}")
        end = starts[i + 1].start() if i + 1 < len(starts) else len(cleaned)
        block = cleaned[m.end() : end].strip()
        raw_blocks[item_id] = block
        am = _READ_ANSWER.search(block)
        if am is None:
            raise BatchError(f"missing ANSWER for {item_id}")
        answers[item_id] = am.group(1).strip()
        em = re.search(r"(?is)EVIDENCE:\s*(.*)$", block)
        evidence[item_id] = em.group(1).strip() if em else ""
    expected = set(expected_ids)
    got = set(answers)
    missing = expected - got
    extra = got - expected
    if missing or extra:
        raise BatchError(f"read id mismatch missing={sorted(missing)} extra={sorted(extra)}")
    return ReadParseResult(answers=answers, evidence=evidence, raw_blocks=raw_blocks)


def parse_batch_reply(text: str, expected_ids: list[str]) -> ParseResult:
    cleaned = _THINK.sub("", text or "", count=1).strip()
    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    labels: dict[str, bool] = {}
    for line in lines:
        m = _LINE.match(line)
        if m is None:
            raise BatchError(f"bad reply line: {line!r}")
        item_id, verdict = m.group(1), m.group(2).lower()
        if item_id in labels:
            raise BatchError(f"duplicate id in reply: {item_id}")
        labels[item_id] = verdict == "yes"
    expected = set(expected_ids)
    got = set(labels)
    missing = expected - got
    extra = got - expected
    if missing or extra:
        raise BatchError(f"id mismatch missing={sorted(missing)} extra={sorted(extra)}")
    return ParseResult(labels=labels, raw_lines=lines)


def check_guards(labels: dict[str, bool], guards: list[JudgeItem]) -> list[str]:
    errors: list[str] = []
    for g in guards:
        if g.expect is None:
            continue
        want = g.expect == "yes"
        got = labels.get(g.item_id)
        if got is None:
            errors.append(f"guard missing: {g.item_id}")
        elif got != want:
            errors.append(f"guard wrong: {g.item_id} expect={g.expect} got={'yes' if got else 'no'}")
    return errors


def chunk_items(items: list, size: int) -> list[list]:
    size = validate_batch_size(size)
    if size == 0:
        return [[it] for it in items]
    return [items[i : i + size] for i in range(0, len(items), size)]


def normalize_answer(text: str) -> str:
    return " ".join((text or "").strip().split()).lower()


def answers_match(a: str, b: str) -> tuple[bool, bool]:
    """Return (exact_match, whitespace_normalized_match)."""
    exact = (a or "") == (b or "")
    return exact, normalize_answer(a) == normalize_answer(b)


def check_pass_invariants(
    *,
    ids_in: list[str],
    ids_out: list[str],
    exclusions: list[str] | None = None,
    ledger_hits: int = 0,
    ledger_hits_expected: int | None = None,
    allow_duplicate_out: bool = False,
) -> PassInvariants:
    excl = list(exclusions or [])
    inv = PassInvariants(
        ids_in=list(ids_in),
        ids_out=list(ids_out),
        exclusions=excl,
        ledger_hits=ledger_hits,
        ledger_hits_expected=ledger_hits if ledger_hits_expected is None else ledger_hits_expected,
    )
    in_set = set(ids_in)
    out_set = set(ids_out)
    excl_set = set(excl)
    if len(ids_out) != len(out_set) and not allow_duplicate_out:
        inv.ok = False
        inv.errors.append("duplicate id in ids_out")
    if out_set - in_set:
        inv.ok = False
        inv.errors.append(f"unknown out ids: {sorted(out_set - in_set)}")
    expected_out = in_set - excl_set
    if out_set != expected_out:
        inv.ok = False
        inv.errors.append(
            f"ids_in != ids_out + exclusions: missing={sorted(expected_out - out_set)} "
            f"extra={sorted(out_set - expected_out)}"
        )
    if inv.ledger_hits != inv.ledger_hits_expected:
        inv.ok = False
        inv.errors.append(
            f"ledger_hits {inv.ledger_hits} != expected {inv.ledger_hits_expected}"
        )
    return inv


def disagree_set(labels: dict[str, bool], baseline: dict[str, bool]) -> set[str]:
    return {i for i in labels if i in baseline and bool(labels[i]) != bool(baseline[i])}


def flips_by_direction(
    labels: dict[str, bool], baseline: dict[str, bool]
) -> tuple[list[str], list[str]]:
    """Lenient = baseline False → True; strict = baseline True → False."""
    lenient: list[str] = []
    strict: list[str] = []
    for i, lab in labels.items():
        if i not in baseline:
            continue
        b = bool(baseline[i])
        g = bool(lab)
        if (not b) and g:
            lenient.append(i)
        elif b and (not g):
            strict.append(i)
    return lenient, strict


def agreement_count(labels: dict[str, bool], baseline: dict[str, bool]) -> tuple[int, int]:
    ids = [i for i in labels if i in baseline]
    k = sum(1 for i in ids if bool(labels[i]) == bool(baseline[i]))
    return k, len(ids)


def position_ok(
    *,
    first_disagree: set[str],
    second_disagree: set[str],
    named_qids: list[str],
    labels_a: dict[str, bool],
    labels_b: dict[str, bool],
    max_diff: int = 1,
) -> tuple[bool, list[str]]:
    errors: list[str] = []
    sym = first_disagree.symmetric_difference(second_disagree)
    if len(sym) > max_diff:
        errors.append(f"disagree-set diff {sorted(sym)} size {len(sym)} > {max_diff}")
    for qid in named_qids:
        matches_a = [i for i in labels_a if i.endswith("/" + qid) or i == qid]
        matches_b = [i for i in labels_b if i.endswith("/" + qid) or i == qid]
        for a, b in zip(sorted(matches_a), sorted(matches_b)):
            if bool(labels_a[a]) != bool(labels_b[b]):
                errors.append(f"named qid {qid} flipped between shuffles")
    return (not errors), errors


def spot_pass(agree: int, n: int, *, min_agree: int = 15) -> bool:
    return agree >= min_agree and n == 16


def batch_size_pass(
    *,
    agree: int,
    n: int,
    lenient: list[str],
    min_agreement: float = 0.95,
    lenient_max: int = 1,
) -> bool:
    if n <= 0:
        return False
    if agree / n < min_agreement:
        return False
    if len(lenient) > lenient_max:
        return False
    return True


def load_guards(path: Path) -> list[JudgeItem]:
    data = json.loads(path.read_text(encoding="utf-8"))
    out: list[JudgeItem] = []
    for raw in data["items"]:
        out.append(
            JudgeItem(
                item_id=raw["id"],
                question_type=data.get("task") or "single-session-user",
                question=raw["question"],
                gold=raw["gold"],
                answer=raw["answer"],
                abstention=bool(data.get("abstention")),
                is_guard=True,
                expect=raw["expect"],
            )
        )
    return out


def judge_item_from_prediction(
    *,
    item_id: str,
    row: dict,
) -> JudgeItem:
    qid = str(row.get("question_id") or "")
    return JudgeItem(
        item_id=item_id,
        question_type=str(row.get("question_type") or "single-session-user"),
        question=str(row.get("question") or ""),
        gold=str(row.get("gold") or ""),
        answer=str(row.get("answer") or ""),
        abstention=qid.endswith("_abs") or bool(row.get("deletion_abstention")),
    )


# Re-export for callers that only import batching.
__all__ = [
    "ALLOWED_JUDGE_SIZES",
    "ALLOWED_READ_SIZES",
    "BATCH_HEADER",
    "READ_BATCH_HEADER",
    "BatchError",
    "BatchSpec",
    "ReadBatchSpec",
    "ItemLedger",
    "JUDGE_PROMPT_V",
    "JudgeItem",
    "ReadItem",
    "PassInvariants",
    "ParseResult",
    "ReadParseResult",
    "agreement_count",
    "answers_match",
    "batch_size_pass",
    "check_guards",
    "check_pass_invariants",
    "chunk_items",
    "disagree_set",
    "flips_by_direction",
    "judge_item_from_prediction",
    "ledger_blob",
    "ledger_digest",
    "ledger_path",
    "load_guards",
    "normalize_answer",
    "pack_judge_batch",
    "pack_read_batch",
    "parse_batch_reply",
    "parse_read_batch_reply",
    "place_guards",
    "position_ok",
    "spot_pass",
    "validate_batch_size",
    "validate_read_batch_size",
]

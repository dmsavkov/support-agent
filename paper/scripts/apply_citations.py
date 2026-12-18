"""Replace [CITE: ...] placeholders in draft-v1.md with verified [@key] citations.

Mappings are slot -> bibkey(s) from paper/data/citations-registry.csv (each verified
2026-12-17 via publisher/arXiv pages; see refs.bib). Idempotent: after running,
no [CITE: remains in the draft (except none). Also drops the v1 placeholder
References paragraph (bibliography is generated from refs.bib by the build).
Run: python paper/scripts/apply_citations.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "paper/draft-v1.md"

MAP = {
    "[CITE: LongMemEval benchmark — dataset construction, S/M settings, question types, abstention probes]": "[@wu2025longmemeval]",
    "[CITE: LoCoMo / long-conversation memory benchmarks — related memory-QA evaluation]": "[@maharana2024locomo]",
    "[CITE: LongMemEval 500-question full set as natural type-mix reference for TVD checks]": "[@wu2025longmemeval]",
    "[CITE: Lost in the Middle — position effects in long-context reading]": "[@liu2023lostmiddle]",
    "[CITE: RAG distractor / irrelevant-context sensitivity studies]": "[@shi2023distracted; @cuconasu2024noise]",
    "[CITE: retrieval recall vs usable-evidence distinction in RAG evaluation]": "[@lewis2020rag]",
    "[CITE: chain-of-thought prompting — brief step-by-step baseline]": "[@wei2022cot]",
    "[CITE: scratchpad / structured intermediate-state prompting]": "[@nye2021scratchpad]",
    "[CITE: test-time reasoning-token scaling in served models]": "[@snell2024testtime]",
    "[CITE: abstention / hallucination calibration on unanswerable questions]": "[@wen2025abstention]",
    "[CITE: enumeration-then-compose strategies for aggregation questions]": "[@yu2024chainofnote]",
    "[CITE: memory-agent / tool-use over conversation history systems]": "[@packer2023memgpt]",
    "[CITE: write-time memory extraction / fact-store architectures (e.g. MemGPT-style)]": "[@zhong2023memorybank; @packer2023memgpt]",
    "[CITE: per-session fact extraction then answer composition costs]": "[@zhong2023memorybank]",
    "[CITE: LLM-as-a-judge validity and style/length bias]": "[@zheng2023judging]",
    "[CITE: clustered bootstrap for paired question-level comparisons]": "[@cameron2015cluster]",
    "[CITE: replicate non-independence / seed variance in LLM evaluation]": "[@miller2024errorbars]",
    "[CITE: exploration vs confirmation / forking-paths reporting in empirical ML]": "[@simmons2011falsepositive]",
    "[CITE: human-agreement spot-check practice for judge validation]": "[@zheng2023judging]",
}

text = DRAFT.read_text(encoding="utf-8")
missing = [k for k in MAP if k not in text]
for old, new in MAP.items():
    text = text.replace(old, new)
refs_block = ("## References\n\n`[CITE]` placeholders only in v1 — resolved, verified bibliography is post-v1 polish work "
              "tracked in `paper/docs/citations-todo.md` (19 slots: benchmark, packing/position, prompting/reasoning/abstention, "
              "agents/extraction, evaluation methodology). No reference is asserted without verification.\n\n")
if refs_block in text:
    text = text.replace(refs_block, "")
    print("removed placeholder References block (bibliography now generated from refs.bib)")
remaining = text.count("[CITE:")
DRAFT.write_text(text, encoding="utf-8")
print(f"replacements applied; missing slots (already applied?): {missing}")
print(f"remaining [CITE: occurrences: {remaining}")
assert remaining == 0, "unmapped CITE placeholders remain"

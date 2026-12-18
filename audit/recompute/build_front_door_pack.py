"""Build front-door/ — the clean project pack (copies of canonical sources).

front-door/ is a snapshot bundle for a first-time reader: story first,
results second, evidence behind. Canonical sources stay in audit/, analysis/,
paper/, spec/stages/; this script copies them and writes MANIFEST.md with
source path + sha256 so drift is detectable. Rerun after any canonical change:
    python audit/recompute/build_front_door_pack.py
0 LLM calls.
"""
from __future__ import annotations
import hashlib, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FD = ROOT / 'front-door'

COPIES = [
    # (source, dest-relative-to-front-door)
    ('audit/START-HERE-newcomer.md', '01-story.md'),
    ('audit/master-stress-table.md', '02-results-table.md'),
    ('paper/draft-v1.md', '03-paper-draft.md'),
    ('audit/registry-insights.csv', 'evidence/registry-insights.csv'),
    ('audit/registry-artifacts.csv', 'evidence/registry-artifacts.csv'),
    ('audit/method-results-inventory.csv', 'evidence/method-results-inventory.csv'),
    ('audit/configuration-inventory.csv', 'evidence/configuration-inventory.csv'),
    ('audit/registry.md', 'evidence/registry.md'),
    ('audit/abstention-reconciliation.md', 'evidence/abstention-reconciliation.md'),
    ('audit/ledger-supplement.md', 'evidence/ledger-supplement.md'),
    ('analysis/judge_validity/checks/s14-v11/report.md', 'evidence/judge-v11-report.md'),
    ('analysis/judge_validity/checks/s14-v11/agreement.json', 'evidence/judge-v11-agreement.json'),
    ('spec/stages/s14-closeout/findings-ledger.json', 'evidence/findings-ledger.json'),
    ('paper/data/numbers.json', 'evidence/numbers.json'),
    ('paper/data/citations-registry.csv', 'evidence/citations-registry.csv'),
    ('paper/refs.bib', 'evidence/refs.bib'),
    ('analysis/judge_validity/README.md', 'evidence/judge-validity-readme.md'),
    ('spec/stages/s16-presentation/checks/p2-controls-fixed.md', 'checks/p2-controls-fixed.md'),
    ('spec/stages/s16-presentation/checks/p3-freecot-long.md', 'checks/p3-freecot-long.md'),
    ('spec/stages/s16-presentation/checks/p3-abs-wrapup.md', 'checks/p3-abs-wrapup.md'),
    ('spec/stages/s16-presentation/checks/p4-reasoning.md', 'checks/p4-reasoning.md'),
    ('spec/stages/s16-presentation/checks/p3-abs.md', 'checks/p3-abs.md'),
    ('spec/stages/s16-presentation/checks/p0-agent-relabel.md', 'checks/p0-agent-relabel.md'),
    ('spec/stages/s16-presentation/checks/p1-presentation.md', 'checks/p1-presentation.md'),
    ('spec/stages/s16-presentation/checks/p3-confirm.md', 'checks/p3-confirm.md'),
    ('spec/stages/s16-presentation/checks/p5-agents.md', 'checks/p5-agents.md'),
    ('spec/stages/s16-presentation/checks/p6-anatomy.md', 'checks/p6-anatomy.md'),
    ('paper/figures/fig1-decomposition.png', 'figures/fig1-decomposition.png'),
    ('paper/figures/fig2-presentation.png', 'figures/fig2-presentation.png'),
    ('paper/figures/fig3-cost-accuracy.png', 'figures/fig3-cost-accuracy.png'),
    ('paper/figures/fig4-anatomy.png', 'figures/fig4-anatomy.png'),
]
for p in sorted((ROOT / 'audit/claims').glob('*.md')):
    COPIES.append((f'audit/claims/{p.name}', f'claims/{p.name}'))

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    FD.mkdir(exist_ok=True)
    try:
        commit = subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD'], text=True, cwd=ROOT).strip()
    except Exception:
        commit = 'unknown'
    rows = []
    for src, dst in COPIES:
        s, d = ROOT / src, FD / dst
        if not s.exists():
            raise SystemExit(f'MISSING SOURCE: {src}')
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(s, d)
        assert sha(s) == sha(d)
        rows.append((dst, src, s.stat().st_size, sha(s)[:12]))
    lines = [
        '# Front-door pack manifest (generated — do not hand-edit)',
        '',
        f'Snapshot of canonical sources at git `{commit}`. Regenerate: `python audit/recompute/build_front_door_pack.py` (0 LLM calls).',
        'Canonical files live in `audit/`, `analysis/`, `paper/`, `spec/stages/`; this folder is a dated copy for first-time readers. If a hash below no longer matches its source, rerun the script.',
        '',
        '| front-door file | canonical source | bytes | sha256[:12] |',
        '|---|---|---:|---|',
    ]
    for dst, src, size, h in rows:
        lines.append(f'| `{dst}` | `{src}` | {size} | `{h}` |')
    lines.append('')
    lines.append(f'Total: {len(rows)} files, {sum(r[2] for r in rows)/1024:.0f} KB.')
    (FD / 'MANIFEST.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'front-door built: {len(rows)} files at {commit}')

if __name__ == '__main__':
    main()

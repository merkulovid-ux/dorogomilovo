"""Refresh the center baseline and explicitly scoped supplementary project mirrors."""
from pathlib import Path
import datetime
import hashlib
import json
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CENTER = Path(r'C:\Users\U_M16X2\Documents\AI workplace')
SUPPLEMENTS = {
    'DOROGOMILOVO_GPT62_WORKING_PROFILE.md': 'Профиль GPT-6.2 для DorogomilovoUnity, рабочие соглашения и промпты ролей.',
    'PROCESS_MODEL.md': 'Task contract, backlog, vertical delivery and actual validation.',
    'SKILL_ROUTER.md': 'Choose applicable skills; ranking does not grant authority.',
    'CODEX_MEMORY_AND_DEVELOPMENT_WORKFLOW_STANDARD_2026-07-22.md': 'Current sources, scoped context, diagnostics and Windows execution.',
    'GRILL_ME_ADOPTION_2026-10-14.md': 'Proportional goal/assumption/decision check; no repeated approvals.',
    'PERSONA_REVIEW_AND_HUMAN_ACCEPTANCE_STANDARD_2026-10-16.md': 'Technical checks and actual user acceptance are distinct; no mandatory role council.',
    'SKILL_CANONICAL_REGISTRY_2026-07-22.md': 'Canonical skill lookup only; other-project expert lists are not project requirements.',
    'UI_DESIGN_SKILLS_ADOPTION_2026-10-14.md': 'Conditional: game UI or review-plan interfaces; no automatic engines or redesign.',
    'OMNIROUTE_DEVELOPMENT_WORKFLOW.md': 'Conditional reference for authorized second opinions; no external calls enabled by copying.',
    'ACTION_DECISION_EVIDENCE_LOOP_STANDARD_2026-07-22.md': 'Apply inspect/adapt and source/decision/evidence distinction; corporate event fields do not become game requirements.',
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    evidence = ROOT / 'Evidence/RulesSync' / stamp
    evidence.mkdir(parents=True)
    tracked = [ROOT / 'AGENTS.md', ROOT / 'BACKLOG.md', ROOT / 'BACKLOG.json']
    tracked += list((ROOT / '.ai-workspace/rules').rglob('*'))
    tracked += list((ROOT / '.ai-workspace/supplemental-standards').rglob('*'))
    tracked += list((ROOT / '.agents/skills/grill-me').rglob('*'))
    tracked += list((ROOT / '.agents/skills/grilling').rglob('*'))
    before = {}
    for path in tracked:
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        before[rel] = digest(path)
        dest = evidence / 'before' / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)

    logs = []
    for operation in ['status', 'update', 'status']:
        result = subprocess.run([sys.executable, '-X', 'utf8', str(CENTER / 'scripts/project_knowledge_system.py'), operation, '--project', str(ROOT)], capture_output=True, text=True, encoding='utf-8')
        logs.append({'operation': operation, 'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
        assert result.returncode == 0, result.stdout + result.stderr
    (evidence / 'baseline-checks.json').write_text(json.dumps(logs, ensure_ascii=False, indent=2), encoding='utf-8')

    # New mirrors have their own manifest; do not hand-edit managed baseline rules.
    manifest_path = ROOT / '.ai-workspace/supplemental-standards/manifest.json'
    previous = json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else {'files': []}
    previous_hash = {item['target']: item['sha256'] for item in previous['files']}
    files = []

    def copy(source, target, scope):
        relative = target.relative_to(ROOT).as_posix()
        if target.exists() and digest(target) != digest(source):
            assert previous_hash.get(relative) == digest(target), 'Local conflict preserved: ' + relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        assert digest(source) == digest(target)
        files.append({'source': str(source), 'target': relative, 'sha256': digest(target), 'scope': scope})

    for name, scope in SUPPLEMENTS.items():
        copy(CENTER / 'workspace_standards' / name, ROOT / '.ai-workspace/supplemental-standards/workspace_standards' / name, scope)
    for name in ['grill-me', 'grilling']:
        source = CENTER / 'skills/domain-experts' / name
        assert (source / 'SKILL.md').exists()
        assert list(source.rglob('*LICENSE*')), 'License missing: ' + name
        for path in source.rglob('*'):
            if path.is_file():
                copy(path, ROOT / '.agents/skills' / name / path.relative_to(source), 'Development-only skill mirror; excluded from Unity Assets and runtime.')

    profile = json.loads((CENTER / 'workspace_standards/project_inheritance_profile.json').read_text(encoding='utf-8'))
    baseline = {Path(x['source']).name for x in profile['rules']}
    inventory = []
    for path in sorted((CENTER / 'workspace_standards').iterdir()):
        if not path.is_file():
            continue
        disposition = ('baseline' if path.name in baseline else 'supplement' if path.name in SUPPLEMENTS else 'not_imported')
        inventory.append({'source': str(path), 'sha256': digest(path), 'disposition': disposition,
                          'reason': SUPPLEMENTS.get(path.name, 'Managed baseline' if disposition == 'baseline' else 'Not selected: historical/report, central configuration, other domain, or conditional capability outside current project increment.')})

    manifest = {'center': str(CENTER), 'created_utc': stamp, 'files': files, 'inventory': inventory,
                'relative_reference_resolution': 'Supplement documents are byte-identical mirrors; resolve upstream relative dependencies against original source in center, not project mirror. Only selected documents are copied.'}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    agents = ROOT / 'AGENTS.md'
    block = '''
## Scoped AI Workspace additions

Read `.ai-workspace/supplemental-standards/README.md` for applicability and source paths.
Apply the center's goal/assumption/decision check using `.agents/skills/grill-me/SKILL.md`
and its required sibling `.agents/skills/grilling/SKILL.md`. An installation request does
not start an interview. Already authorized clear work proceeds; ask only material unresolved
choices. Use the user's interactive incremental cycle: one backlog increment, visible
artifact and actual checks, then user feedback before detailed dependent work.
Canonical baseline remains `.ai-workspace/rules`; supplementary copies have their own manifest.
Center snapshots and other-project examples are context, not automatically project instructions.
'''
    text = agents.read_text(encoding='utf-8')
    if '## Scoped AI Workspace additions' not in text:
        agents.write_text(text.rstrip() + '\n' + block, encoding='utf-8')
    readme = '# Дополнительные правила AI Workspace\n\nДата проверки: ' + stamp[:8] + '. Канонический центр: `' + str(CENTER) + '`.\n\n'
    readme += 'Девять базовых правил обслуживает штатный project_knowledge_system.py. Дополнения ниже скопированы побайтно отдельным механизмом Tools/sync_project_standards.py; manifest.json содержит SHA-256 и область применения. Относительные ссылки внутри копий разрешать относительно оригинала в центре. Необязательные инструменты и чужие проектные правила не включаются автоматически.\n\n'
    for name, scope in SUPPLEMENTS.items():
        readme += '- [' + name + '](workspace_standards/' + name + '): ' + scope + '\n'
    readme += '\nНавыки: `.agents/skills/grill-me` и `.agents/skills/grilling`, оба с лицензиями. Шесть game-* скиллов уже установлены в центре и Codex; provenance: Evidence/SkillSetup/installed-skills.json.\n'
    (manifest_path.parent / 'README.md').write_text(readme, encoding='utf-8')
    changes = []
    for rel, old in before.items():
        target = ROOT / rel
        changes.append({'path': rel, 'before': old, 'after': digest(target) if target.exists() else None,
                        'status': 'unchanged' if target.exists() and digest(target) == old else 'changed' if target.exists() else 'missing'})
    assert not any(x['status'] == 'missing' for x in changes)
    managed_updates = {item['target'] for item in files}
    managed_updates.update(action['target'] for action in json.loads(logs[1]['stdout'])['rules']
                           if action['action'] in ('created', 'updated'))
    generated = {manifest_path.relative_to(ROOT).as_posix(),
                 (manifest_path.parent / 'README.md').relative_to(ROOT).as_posix(), 'AGENTS.md'}
    assert all(x['status'] == 'unchanged' for x in changes
               if x['path'] not in managed_updates | generated)

    original_agents = (evidence / 'before/AGENTS.md').read_text(encoding='utf-8')
    assert agents.read_text(encoding='utf-8').startswith(original_agents.rstrip())
    result = {'baseline_rules': len(profile['rules']), 'supplementary_rules': len(SUPPLEMENTS),
              'skill_packages': ['grill-me', 'grilling'], 'mirrors_verified': len(files),
              'preservation': changes, 'prior_content_preserved': True, 'backlog_unchanged': True,
              'center_files_modified': False, 'runtime_dependencies_added': False}
    (evidence / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (evidence / 'REPORT.md').write_text('# Rules sync\n\nBaseline checked; scoped supplements copied; grill-me and grilling mirrored with licenses. All copied hashes match center. Backlog unchanged; per-file changes recorded in verification.json. AGENTS content preserved and routing appended. No center changes, runtime dependencies or external calls.\n\nSee verification.json, baseline-checks.json and .ai-workspace/supplemental-standards/manifest.json. Unselected files are inventoried with scope reasons; no claim of adopting the entire center.\n', encoding='utf-8')
    print(json.dumps({'evidence': str(evidence), **{k: v for k, v in result.items() if k != 'preservation'}}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

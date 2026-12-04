"""Validate the repository's portable skill without third-party dependencies."""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'ukrstat'


def main():
    text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    frontmatter = text.split('---', 2)
    assert len(frontmatter) == 3 and not frontmatter[0].strip(), 'Missing YAML frontmatter'
    assert re.search(r'^name: ukrstat$', frontmatter[1], re.MULTILINE), 'Invalid skill name'
    assert re.search(r'^description: .+', frontmatter[1], re.MULTILINE), 'Missing description'
    for path in SKILL.rglob('*.py'):
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
    for doc in [ROOT / 'README.md', ROOT / 'CONTRIBUTING.md', ROOT / 'RESEARCH.md', *SKILL.rglob('*.md')]:
        contents = doc.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^\s)]+)\)', contents):
            if '://' in target or target.startswith('#'):
                continue
            assert (doc.parent / target.split('#')[0]).exists(), f'Broken link in {doc}: {target}'
    assert (SKILL / 'agents/openai.yaml').is_file(), 'Missing Codex UI metadata'
    print('Skill metadata, Python syntax, and local documentation links are valid.')


if __name__ == '__main__':
    main()

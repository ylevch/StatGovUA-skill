"""Build a portable ZIP containing only the publishable skill files."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    output = ROOT / 'dist/ukrstat.zip'
    output.parent.mkdir(exist_ok=True)
    files = sorted(p for p in (ROOT / 'ukrstat').rglob('*')
                   if p.is_file() and '__pycache__' not in p.parts and p.suffix in {'.md', '.py', '.yaml'})
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(ROOT).as_posix())
        archive.write(ROOT / 'LICENSE', 'LICENSE')
    with zipfile.ZipFile(output) as archive:
        assert archive.testzip() is None
        assert 'ukrstat/SKILL.md' in archive.namelist()
    print(f'Packaged {len(files)} files: {output}')


if __name__ == '__main__':
    main()

from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
import hashlib
import json
import os
import shutil
import tarfile

root = Path(__file__).resolve().parent
metadata = json.loads((root / 'source-info.json').read_text())
archive = root / 'site.tar.gz'
with archive.open('wb') as output:
    for number in range(1, 11):
        with (root / f'site.part{number:02}').open('rb') as part:
            shutil.copyfileobj(part, output)
assert hashlib.sha256(archive.read_bytes()).hexdigest() == metadata['archive_sha256'], 'Archive checksum mismatch'
target = root / '_site'
target.mkdir(exist_ok=True)
count = 0
with tarfile.open(archive) as source:
    for item in source.getmembers():
        path = PurePosixPath(item.name)
        assert not path.is_absolute() and '..' not in path.parts, 'Unsafe archive path'
        assert item.isfile() or item.islnk(), 'Unexpected archive entry'
        destination = target.joinpath(*path.parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        # Write regular files even for deduplicated archive entries. Pages artifacts prohibit hard links.
        with source.extractfile(item) as incoming, destination.open('wb') as outgoing:
            shutil.copyfileobj(incoming, outgoing)
        count += 1
assert count == metadata['file_count'], 'Incomplete site export'
origin = os.environ.get('SITE_ORIGIN', 'https://tskl160oedfwtl-oss.github.io').rstrip('/')
parsed = urlsplit(origin)
assert parsed.scheme == 'https' and parsed.netloc and not parsed.path
old_origin = 'https://svet-istoriy-bekhan.carefreepivot1.chatgpt.site'
for file in target.rglob('*'):
    if file.is_file() and file.suffix in {'.html', '.js', '.json', '.xml', '.txt', '.css'}:
        before = file.read_text()
        after = before.replace(old_origin, origin)
        if file.name == 'useful.js':
            after = after.replace(f"origin='{origin}'", 'origin=location.origin')
        if file.name == 'app.js':
            after = after.replace(f"'{origin}/?watch='+activeFilm", "location.origin+'/?watch='+activeFilm")
        if after != before:
            file.write_text(after)
from apply_updates import apply
apply(target, origin)
(target / '.nojekyll').touch()
videos = {
    'do-adama.mp4': '0ee8927fb18316c238761e11f03d2d42f35a61921775e6073765096770eef943',
    'abu-bakr.mp4': '5d98de5920173668b6f2f87f1d5bbe4749c493d470772dd9d128a19971d7ff0b',
}
for name, expected in videos.items():
    assert hashlib.sha256((target / 'assets' / name).read_bytes()).hexdigest() == expected, 'Video changed'
print(f'Built {sum(p.is_file() for p in target.rglob("*"))} static files for {origin}. Both videos verified unchanged.')

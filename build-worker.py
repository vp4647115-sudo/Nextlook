from base64 import b64encode
import json
from pathlib import Path
import runpy

data = runpy.run_path('build.py')
dist = Path('dist')
output = dist / 'server'
output.mkdir(exist_ok=True)
assets = {}
extensions = {'.html', '.css', '.js', '.txt', '.svg', '.xml', '.webp'}
for path in sorted(dist.rglob('*')):
    relative = path.relative_to(dist)
    if (
        path.is_file() and not path.is_symlink() and path.suffix in extensions
        and not path.is_relative_to(output)
        and not any(part.startswith('.') for part in relative.parts)
    ):
        assets['/' + path.relative_to(dist).as_posix()] = (
            b64encode(path.read_bytes()).decode() if path.suffix == '.webp' else path.read_text()
        )
# The deployable worker is a self-contained ES module.
services = [name for _, name, *_ in data['services']] + ['Multiple services', data['brochure_service'], data['call_service']]
worker = Path('worker/index.mjs').read_text().split('\n', 1)[1]
(output / 'index.js').write_text(
    f'const assets = {json.dumps(assets, ensure_ascii=False)};\n'
    f'const services = {json.dumps(services, ensure_ascii=False)};\n'
    + worker
)

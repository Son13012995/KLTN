from pathlib import Path
import json
from PIL import Image, ImageChops

w = Path(__file__).parent
old = w / 'render_tssc_v3'
new = w / 'render_tssc_v5'
def pages(folder):
    return sorted(folder.glob('page-*.png'), key=lambda p: int(p.stem.split('-')[-1]))

before, after = pages(old), pages(new)
assert len(before) == len(after) == 56
changed = []
for i, (a, b) in enumerate(zip(before, after), 1):
    with Image.open(a) as x, Image.open(b) as y:
        bbox = ImageChops.difference(x.convert('RGB'), y.convert('RGB')).getbbox()
        if bbox:
            changed.append({'pdf_page': i, 'image': str(b), 'bbox': bbox})

used = json.loads((w / 'page_map_used_v4_tssc.json').read_text(encoding='utf8'))
actual = json.loads((w / 'page_map.json').read_text(encoding='utf8'))
diff = [{'entry': k, 'used': used.get(k), 'actual': actual.get(k)}
        for k in sorted(set(used) | set(actual)) if used.get(k) != actual.get(k)]
stats = json.loads((new / 'layout_stats.json').read_text(encoding='utf8'))
outside = [s for s in stats if s['outside']]
result = {'pages': len(after), 'changed_pages_from_verified_v3': changed,
          'page_map_entries': len(actual), 'page_map_differences': diff,
          'outside_printable_area': outside}
(w / 'FINAL_RENDER_CHECK.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps(result, ensure_ascii=False, indent=2))
assert not diff and not outside

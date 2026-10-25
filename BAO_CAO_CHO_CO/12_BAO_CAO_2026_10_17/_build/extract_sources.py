from pathlib import Path
import json
from pypdf import PdfReader

ROOT = Path('D:/KLTN')
OUT = Path(__file__).parent
specs = {
 'lp': ('part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf', [1,4,5,6,7,8,9]),
 'rashidi': ('part2/p_rashidi_120707.pdf', [1,4,31,32,33,34,35,36,37,38,39,40,41,45,46,49,50,90,91,92,93,94,129,130,131,132,133,138,139]),
 'duckworth': ('part1/20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf', [1,91,92,93,94,95,96,97,98,99,100,101,102,148,153,154,155,156,167,168,172,173,174,175,177,178,179,180,181]),
}
for key, (rel, pages) in specs.items():
 reader = PdfReader(ROOT / rel)
 data = {str(p):reader.pages[p-1].extract_text() for p in pages}
 (OUT / (key+'_pages.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
 print(key,len(reader.pages), 'pages extracted',len(data))

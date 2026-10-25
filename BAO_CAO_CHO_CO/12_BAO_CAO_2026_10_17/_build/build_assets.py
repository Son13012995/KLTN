from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent/'python_deps'))
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import fitz

P=Path(__file__).parent
out=P/'assets';out.mkdir(exist_ok=True)
slides=json.loads((P/'slides.json').read_text(encoding='utf-8'))
plt.rcParams['mathtext.fontset']='dejavusans'
for s in slides:
 for key in ['formula','formula2']:
  if key not in s:continue
  fig=plt.figure(figsize=(12,1.1),dpi=200)
  fig.patch.set_alpha(0)
  fig.text(.5,.5,'$'+s[key]+'$',ha='center',va='center',fontsize=28,color='#143340')
  file=out/f"formula_{s['number']}_{key}.png"
  fig.savefig(file,bbox_inches='tight',pad_inches=.15,transparent=True)
  plt.close(fig)
print('Equation images ready')

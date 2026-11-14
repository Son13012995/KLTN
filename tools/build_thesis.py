"""Compile with pdfLaTeX/BibTeX, retain logs and fail on compilation errors."""
from pathlib import Path
import argparse
import json
import os
import subprocess


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--tex-bin',required=True);parser.add_argument('--directory',default='report/latex');parser.add_argument('--baseline',action='store_true');args=parser.parse_args()
    root=Path(__file__).resolve().parents[1];work=(root/args.directory).resolve();bin_dir=Path(args.tex_bin).resolve()
    env=dict(os.environ);env['PATH']=str(bin_dir)+os.pathsep+env.get('PATH','')
    phases=[['pdflatex.exe','-interaction=nonstopmode','-halt-on-error','thesis.tex']]
    if not args.baseline:phases += [['bibtex.exe','thesis'],*([['pdflatex.exe','-interaction=nonstopmode','-halt-on-error','thesis.tex']]*2)]
    records=[]
    for index,phase in enumerate(phases,1):
        result=subprocess.run([str(bin_dir/phase[0]),*phase[1:]],cwd=work,env=env,capture_output=True)
        (work/f'build-{index}.txt').write_bytes(result.stdout+result.stderr)
        records.append(dict(command=phase,returncode=result.returncode))
        if result.returncode:
            print((result.stdout+result.stderr).decode('utf-8',errors='replace')[-2600:])
            (work/'BUILD_RESULT.json').write_text(json.dumps(dict(status='failed',phases=records),indent=2)+'\n',encoding='utf-8')
            return result.returncode
    log=(work/'thesis.log').read_text(encoding='utf-8',errors='replace')
    warnings=[line.strip() for line in log.splitlines() if any(t in line for t in ['Overfull','undefined','Missing character','Float too large'])]
    (work/'BUILD_RESULT.json').write_text(json.dumps(dict(status='compiled',phases=records,warnings=warnings),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(str(work/'thesis.pdf'));print(json.dumps(warnings,ensure_ascii=False,indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())

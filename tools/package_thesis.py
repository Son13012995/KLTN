"""Package the reviewed PDF and its self-contained official-template sources."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
import json
import re
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    sys.path.insert(0,'C:/KLTN/.pdf-tools')
    import pymupdf
    work=ROOT/'report/latex';original=ROOT/'report/template-original';baseline=ROOT/'report/template-baseline'
    baseline.mkdir(exist_ok=True)
    # Build tools overwrite source .lof/.lot files; archive those outputs, then restore ZIP bytes.
    template_zip=original/'official-template.zip'
    with ZipFile(template_zip) as z:
        for name in ['thesis.pdf','thesis.log','thesis.blg','thesis.bbl','thesis.aux','thesis.lof','thesis.lot']:
            if (original/name).exists():shutil.copy2(original/name,baseline/name)
        for item in z.infolist():
            if item.is_dir():continue
            p=(original/item.filename).resolve();assert p.is_relative_to(original.resolve())
            if p.read_bytes()!=z.read(item):p.write_bytes(z.read(item))
    source_manifest=json.loads((original/'SOURCE_MANIFEST.json').read_text(encoding='utf-8'))
    assert all(sha(original/name)==value for name,value in source_manifest['files'].items())
    build=json.loads((work/'BUILD_RESULT.json').read_text(encoding='utf-8'))
    assert build['status']=='compiled' and not build.get('errors', []), 'Resolve blocking LaTeX errors before packaging'
    main_tex=(work/'thesis.tex').read_text(encoding='utf-8')
    original_tex=(original/'thesis.tex').read_text(encoding='utf-8')
    protected=[r'\documentclass[a4paper,13pt]{report}',r'\usepackage[utf8]{vietnam}',r'\changefontsizes{13pt}',r'\usepackage[left=3cm,right=2cm,top=2.5cm,bottom=3cm]{geometry}',r'\sectionfont{\fontsize{15}{15}\selectfont}',r'\subsectionfont{\fontsize{13}{15}\selectfont}',r'\renewcommand{\baselinestretch}{1.3}',r'\setlength{\parskip}{0.4em}',r'\setlength{\parindent}{0pt}']
    assert all(line in main_tex and line in original_tex for line in protected)
    doc=pymupdf.open(work/'thesis.pdf');text='\n'.join(p.get_text() for p in doc)
    assert not any(name in text for name in ['Nguyễn Văn A','Nguyen Van A','THESIS TITLE','TIÊU ĐỀ KHOÁ LUẬN'])
    layout=json.loads((ROOT/'report/qa/layout.json').read_text(encoding='utf-8'))
    assert not layout['outside_page'] and layout['pages']==len(doc)
    auxiliary=(work/'thesis.aux').read_text(encoding='utf-8')
    counts={name:len(re.findall(pattern,auxiliary)) for name,pattern in dict(equations=r'\\newlabel\{eq:',figures=r'\\newlabel\{fig:',tables=r'\\newlabel\{tab:',algorithms=r'\\newlabel\{alg:').items()}
    counts['cited_references']=len(re.findall(r'\\bibitem', (work/'thesis.bbl').read_text(encoding='utf-8')))
    counts['bibtex_entries']=len(re.findall(r'^@', (work/'references.bib').read_text(encoding='utf-8'),re.M))
    writeup='''# Biên dịch nguồn khóa luận

Đây là bộ nguồn LaTeX theo template chính thức do người dùng cung cấp, đã biên dịch và kiểm tra bố cục. Tệp chính: `thesis.tex`.

## Biên dịch

Chọn pdfLaTeX trên Overleaf, hoặc dùng TeX Live có các package trong preamble (gồm vntex/vietnam, bigfoot/perpage, koma-script, longtable và etoolbox). Chạy:

```text
pdflatex -interaction=nonstopmode -halt-on-error thesis.tex
bibtex thesis
pdflatex -interaction=nonstopmode -halt-on-error thesis.tex
pdflatex -interaction=nonstopmode -halt-on-error thesis.tex
```

Không đổi font, lề, giãn dòng hoặc cấu trúc các style của mẫu. `content-support.tex` hỗ trợ bảng, dẫn chéo và định dạng nội dung, không thay font của template. Dòng bibliographystyle{plain} trùng ở cuối mẫu gốc đã được bỏ trong bản làm việc, giữ unsrt ban đầu để BibTeX chạy đúng.

## Trước khi nộp

Thông tin cá nhân/GVHD vẫn trống theo yêu cầu. Lời cảm ơn lấy từ Pre_final; thông tin người hướng dẫn vẫn để trống. Sinh viên cần xác nhận nội dung, phần đóng góp và khai báo AI; thực hiện DoiT và các xác nhận của GVHD/Khoa. Bản build chưa thay thế các thủ tục đó.

Giao thức báo cáo: toàn tập493clip; TSSC chính, TriG-LDA mở rộng; ranh giới clip và K có trước; 14tâm vật thể học tự động. Mã/hồ sơ nghiên cứu khác vẫn được giữ trong repository.
'''
    (work/'README_BUILD.md').write_text(writeup.replace('toàn tập493clip','toàn tập 493 clip').replace('14tâm','14 tâm'),encoding='utf-8')
    active=re.sub(r'%[^\n]*','',main_tex)
    files={'thesis.tex','cover.tex','content-support.tex','references.bib','README_BUILD.md','ASSEMBLY_MANIFEST.json'}
    files.update(name+'.tex' if not name.endswith('.tex') else name for name in re.findall(r'\\input\{([^}]+)\}',active))
    files.update(str(p.relative_to(work)).replace('\\','/') for p in (work/'figures').iterdir() if p.is_file())
    dest=ROOT/'submission';pdf=dest/'KHOA_LUAN_TSSC_LATEX_2026_11_15.pdf';zip_path=dest/'KHOA_LUAN_TSSC_LATEX_SOURCE_2026_11_15.zip'
    shutil.copy2(work/'thesis.pdf',pdf)
    with ZipFile(zip_path,'w',ZIP_DEFLATED) as z:
        for rel in sorted(files):z.write(work/rel,rel)
    evidence=ROOT/'docs/evidence/latex';evidence.mkdir(parents=True,exist_ok=True)
    for rel in ['BUILD_RESULT.json','ASSEMBLY_MANIFEST.json']:
        shutil.copy2(work/rel,evidence/rel)
    report=dict(date='2026-11-15',pdf_sha256=sha(pdf),pages=len(doc),counts=counts,template_source_hashes_preserved=True,protected_font_layout_lines_preserved=protected,custom_style_files_in_zip=[n for n in source_manifest['files'] if n.endswith(('.sty','.cls'))],compile_errors=build.get('errors',[]),compile_warnings=build['warnings'],compile_diagnostics=build.get('diagnostics',{}),outside_page=layout['outside_page'],font_families=layout['fonts'],visual_review='All pages reviewed as contact sheets; table/algorithm/equation and changed pages also opened individually.',remaining=['personal information and supervisor details','student confirmation of contribution and AI disclosure','DoiT and GVHD/Khoa approvals'])
    (evidence/'QA_REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (dest/'FILE_MANIFEST.json').write_text(json.dumps(dict(date='2026-11-15',files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in [pdf,zip_path]},source_files=sorted(files)),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(pdf=str(pdf),source_zip=str(zip_path),pages=len(doc),counts=counts),ensure_ascii=False))


if __name__=='__main__':main()

"""Assemble existing thesis content inside the supplied official template.

The original ZIP/tree stays unchanged. No .sty/.cls/font definition is edited.
Run with Python 3.12 and --pandoc PATH. Outputs go only to report/latex/.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'report/latex'
SOURCE=ROOT/'report/content/markdown'


def escape(text):
    mapping={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}
    return ''.join(mapping.get(c,c) for c in text)


def math_prose(text):
    parts=text.split('$')
    return ''.join('$'+v+'$' if i%2 else escape(v) for i,v in enumerate(parts))


def plain(inlines):
    return ''.join(x['c'] if x['t']=='Str' else ' ' if x['t'] in ['Space','SoftBreak','LineBreak'] else '' for x in inlines)


def keep_short_tables_together(tex):
    start_pattern=re.compile(r'\\begin\{longtable\}\[\]\{')
    result=[];cursor=0
    for match in start_pattern.finditer(tex):
        level=1;end_columns=match.end()
        while level:
            ch=tex[end_columns]
            if ch=='{':level+=1
            elif ch=='}':level-=1
            end_columns+=1
        end_table=tex.index(r'\end{longtable}',end_columns)+len(r'\end{longtable}')
        body=tex[end_columns:end_table-len(r'\end{longtable}')]
        if not any(r'\label{'+label+'}' in body for label in ['tab:2-1','tab:4-5']):continue
        caption=re.search(r'\\caption\{.*?\\label\{[^}]+\}\\tabularnewline',body,re.S)
        assert caption and r'\endfirsthead' in body and r'\endlastfoot' in body
        head=body[:body.index(r'\endfirsthead')].replace(caption[0],'')
        rows=body.split(r'\endlastfoot',1)[1]
        cap=caption[0].replace(r'\tabularnewline','')
        columns=tex[match.end():end_columns-1]
        replacement=r'\begin{table}[htbp]\centering\small\setlength{\tabcolsep}{4pt}'+'\n'+cap+'\n'+r'\begin{tabular}{'+columns+'}'+head+rows+r'\bottomrule\end{tabular}\end{table}'
        result.extend([tex[cursor:match.start()],replacement]);cursor=end_table
    result.append(tex[cursor:]);return ''.join(result)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--pandoc',required=True);args=parser.parse_args()
    original=ROOT/'report/template-original'
    if not (original/'thesis.tex').is_file():raise FileNotFoundError('Extract official ZIP first')
    def pandoc(text,from_format='markdown',to='latex'):
        return subprocess.run([args.pandoc,'-f',from_format,'-t',to,'--natbib','--syntax-highlighting=idiomatic','--top-level-division=chapter'],input=text.encode('utf-8'),capture_output=True,check=True).stdout.decode('utf-8').replace('\r\n','\n')
    def write(rel,text):
        p=WORK/rel;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text('\n'.join(line.rstrip() for line in text.rstrip().splitlines())+'\n',encoding='utf-8')
    mappings=['chapters/c1/c1_introduction.tex','chapters/c2/c2_chapter.tex','chapters/c3/c3_chapter.tex','chapters/c4/c4_chapter.tex','chapters/conclusion.tex']
    all_labels={};audit=[]
    for i,destination in enumerate(mappings,1):
        text=(SOURCE/f'chuong{i}.md').read_text(encoding='utf-8-sig')
        text=text.replace('Khóa luận gồm năm chương.','Khóa luận gồm bốn chương và phần kết luận riêng.').replace('Chương 5 tổng kết đóng góp và hướng phát triển.','Phần kết luận tổng kết đóng góp và hướng phát triển.')
        text=text.replace('Cả năm lần huấn luyện toàn tập đạt tiêu chí dừng định lượng ở vòng 580,', 'Trên năm hạt giống, mô hình cho cùng kết quả tối ưu xác định và đạt tiêu chí dừng định lượng ở vòng 580,')
        if i==4:
            text=text.replace('Mốc 150–200 trên đường cong', 'Các phân hoạch khởi tạo phổ trùng nhau được chuẩn hóa chỉ số cụm và dùng lại phép tối ưu MAP xác định; số hạt giống không đồng nghĩa với số lần tối ưu độc lập. Mốc 150–200 trên đường cong')
        doc=json.loads(pandoc(text,to='json'))
        blocks=[];pending=None;table_index=0;figure_index=0;equation_index=0
        for block_index,block in enumerate(doc['blocks']):
            following=doc['blocks'][block_index+1] if block_index+1<len(doc['blocks']) else None
            if block['t']=='Para' and following and following['t']=='Table' and re.match(r'^Bảng \d+\.\d+ ',plain(block['c'])):
                pending=block;continue
            if block['t']=='Table':
                table_index+=1
                if pending is None:raise ValueError('Table caption missing')
                title=plain(pending['c']);number=re.match(r'^Bảng (\d+\.\d+) ',title).group(1)
                label='tab:'+number.replace('.','-');all_labels['Bảng '+number]=label
                caption=copy.deepcopy(pending);caption['c']=caption['c'][4:]
                block['c'][0][0]=label;block['c'][1]=[None,[caption]]
                n=len(block['c'][2]);weights=[1/n]*n
                if number=='4.6':weights=[.31,.138,.138,.138,.138,.138]
                elif n==2:weights=[.58,.42]
                elif number=='3.2':weights=[.17,.19,.22,.23,.19]
                for col,width in zip(block['c'][2],weights):col[1]={'t':'ColWidth','c':width}
                if number=='4.6':
                    cells=block['c'][3][1][0][1]
                    for cell,title in zip(cells,['Phương pháp','h','c','V','ARI','AMI']):
                        cell[4]=[{'t':'Plain','c':[{'t':'Str','c':title}]}]
                pending=None
            elif pending is not None:
                raise ValueError('Caption not followed by table')
            if block['t']=='Figure':
                figure_index+=1
                caption=block['c'][1][1][0]
                number=re.match(r'^Hình (\d+\.\d+) ',plain(caption['c'])).group(1)
                label=block['c'][0][0];all_labels['Hình '+number]=label
                caption['c']=caption['c'][4:]
            if block['t']=='CodeBlock' and 'algorithm' in block['c'][0][1]:
                lines=block['c'][1].splitlines();m=re.match(r'Thuật toán (\d+\.\d+) (.*)',lines[0]);assert m
                label='alg:'+m[1].replace('.','-');all_labels['Thuật toán '+m[1]]=label
                body='\n'.join(r'\noindent '+math_prose(line)+r'\par' for line in lines[1:] if line.strip())
                block={'t':'RawBlock','c':['latex',r'\begin{algorithm}[htbp]'+'\n'+r'\caption{'+escape(m[2])+'}'+r'\label{'+label+'}\n'+r'\begin{minipage}{\linewidth}\small'+'\n'+body+'\n'+r'\end{minipage}\end{algorithm}']}
            def number_math(value):
                nonlocal equation_index
                if isinstance(value,dict):
                    if value.get('t')=='Math' and value['c'][0]['t']=='DisplayMath':
                        equation_index+=1
                        return {'t':'RawInline','c':['latex',r'\begin{equation}'+value['c'][1]+r'\label{eq:'+str(i)+'-'+str(equation_index)+'}'+r'\end{equation}']}
                    return {k:number_math(v) for k,v in value.items()}
                if isinstance(value,list):return [number_math(v) for v in value]
                return value
            blocks.append(number_math(block))
        doc['blocks']=blocks
        tex=pandoc(json.dumps(doc,ensure_ascii=False),from_format='json')
        tex=keep_short_tables_together(tex)
        tex=re.sub(r'\\includegraphics\[[^]]*\]',r'\\includegraphics[width=0.95\\linewidth,height=0.42\\textheight,keepaspectratio]',tex)
        if i==3:
            tex=re.sub(r'\\chapter\{Phương pháp TSSC và mở rộng\s+TriG-LDA\}',lambda m:r'\chapter[Phương pháp TSSC và mở rộng TriG-LDA]{Phương pháp TSSC\\và mở rộng TriG-LDA}',tex)
        if i==5:
            tex=tex.replace(r'\chapter{Kết luận}',r'\chapter*{Kết luận}\addcontentsline{toc}{chapter}{Kết luận}')
            tex=tex.replace(r'\section{',r'\section*{')
        if i==4:
            extra=r'''\section{Hiện thực demo và kiểm thử tái lập}
\label{sec:implementation-and-tests}

Lớp lệnh demo có các chế độ kiểm tra nguồn, chấm lại dự đoán đã lưu và huấn luyện mới. Chế độ chấm lại không tạo mô hình benchmark mới; chế độ huấn luyện mới khởi tạo bộ học trên đặc trưng đã chuẩn bị và ghi kết quả vào thư mục riêng. Vì vậy, demo này kiểm chứng đường học từ đặc trưng, chưa thay thế việc trích lại toàn bộ quan sát từ dữ liệu thô. Các thành phần điều phối, xuất báo cáo và chuyển đổi định dạng có sự hỗ trợ của Codex, được khai báo ở đầu báo cáo và trong nhật ký của dự án.

\begin{table}[htbp]\centering\small
\caption{Các kiểm tra tái lập đại diện của phần mềm}\label{tab:software-checks}
\begin{tabular}{p{0.25\linewidth}p{0.38\linewidth}p{0.28\linewidth}}
\toprule Kiểm tra & Phạm vi & Kết quả ghi nhận \\\midrule
Kiểm thử lõi & Các phép cập nhật số học, ràng buộc và đầu vào mô hình & 9/9 kiểm thử qua \\
Kiểm thử lớp lệnh & Tham số sai, trạng thái lỗi, báo cáo toàn tập và chống ghi đè & 4/4 kiểm thử qua \\
Học mới đại diện & Gibbs, TSSC và PAM; toàn tập, hạt giống 501 & 3 lượt học hoàn tất \\
Học mới TriG-LDA & Toàn tập, hạt giống 501 & Hội tụ 580 vòng; $V=0{,}70806$ \\
Môi trường cài mới & Clone độc lập, artifact bổ sung cục bộ và dependency khóa phiên bản & Kiểm tra nguồn, chấm lại điểm và học mới TriG-LDA qua \\
\bottomrule\end{tabular}\end{table}

Bảng~\ref{tab:software-checks} mô tả các đường thực thi đã được chạy và lưu biên bản. Một hạt giống đại diện chưa thay thế việc học lại toàn bộ cấu hình; các kiểm thử số học cũng không tự chứng minh chất lượng phân cụm trên dữ liệu khác. Kết quả benchmark trong các bảng trước vẫn được xác định theo giao thức toàn tập và nhóm hạt giống đã nêu.

'''
            contribution=pandoc((ROOT/'report/content/contribution-statement.md').read_text(encoding='utf-8'))
            extra=extra.replace(r'\label{sec:implementation-and-tests}',r'\label{sec:implementation-and-tests}'+'\n\n'+contribution)
            tex=tex.replace(r'\section{Tổng kết chương}',extra+r'\section{Tổng kết chương}')
        write(destination,tex)
        audit.append(dict(source=f'report/content/markdown/chuong{i}.md',destination=destination,tables=table_index,figures=figure_index,equations=equation_index))
    # Only references that point to this document are converted, leaving literature figure numbers intact.
    for destination in mappings:
        p=WORK/destination;tex=p.read_text(encoding='utf-8')
        for phrase,label in sorted(all_labels.items(),key=lambda kv:-len(kv[0])):
            tex=re.sub(re.escape(phrase)+r'(?![\d.])',lambda m:phrase.rsplit(' ',1)[0]+r'~\ref{'+label+'}',tex)
        p.write_text(tex,encoding='utf-8')
    # Pandoc derives identical IDs for repeated headings in separate chapters.
    # Scope collisions to the chapter without changing visible headings or text.
    from collections import Counter
    label_counts=Counter(label for destination in mappings
                         for label in re.findall(r'\\label\{([^}]+)\}',(WORK/destination).read_text(encoding='utf-8')))
    for chapter,destination in enumerate(mappings,1):
        p=WORK/destination;tex=p.read_text(encoding='utf-8')
        for label,count in label_counts.items():
            if count>1:
                scoped=f'{label}-chapter-{chapter}'
                tex=tex.replace(r'\label{'+label+'}',r'\label{'+scoped+'}')
                tex=tex.replace(r'\ref{'+label+'}',r'\ref{'+scoped+'}')
        p.write_text(tex,encoding='utf-8')
    for image in (ROOT/'report/content/figures').glob('*'):shutil.copy2(image,WORK/'figures'/image.name)
    shutil.copy2(ROOT/'report/content/references.bib',WORK/'references.bib')
    main_tex=(original/'thesis.tex').read_text(encoding='utf-8-sig')
    title='Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người'
    main_tex=main_tex.replace(r'\title{Tiêu đề khoá luận}',r'\title{'+title+'}').replace(r'\author{Nguyễn Văn A}',r'\author{}')
    # The supplied source has two competing bibstyles. Keep its first style, unsrt.
    main_tex=main_tex.replace(r'\bibliographystyle{plain}','% Duplicate bibliography style removed; original unsrt retained.')
    main_tex=main_tex.replace(r'\begin{document}',r'\input{content-support}'+'\n'+r'\begin{document}')
    main_tex=main_tex.replace('% Abstract Vietnamese',r'\input{chapters/ai-disclosure}\newpage\cleardoublepage'+'\n% Abstract Vietnamese')
    main_tex=main_tex.replace(r'\addcontentsline{toc}',r'\phantomsection\addcontentsline{toc}')
    main_tex=main_tex.replace(r'\begin{document}',r'\hypersetup{pdftitle={'+title+r'},pdfauthor={}}'+'\n'+r'\begin{document}')
    # The template suppresses front-matter page numbers; unique internal anchors
    # prevent every unnumbered page from receiving the same PDF destination.
    main_tex=main_tex.replace(r'pdfauthor={}}',r'pdfauthor={},hypertexnames=false}')
    main_tex=main_tex.replace(r'\addcontentsline{toc}{chapter}{\listtablename}',
                            r'\addcontentsline{toc}{chapter}{\texorpdfstring{\listtablename}{Danh sách bảng}}')
    main_tex=main_tex.replace('% Abstract English\n'+r'\input{chapters/abtract_en}\newpage\cleardoublepage','% Vietnamese thesis: English abstract omitted by author request.')
    write('thesis.tex',main_tex)
    write('content-support.tex',r'''% Compatibility for generated content; original font/style definitions are unchanged.
\usepackage{longtable,array,etoolbox}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\providecommand{\pandocbounded}[1]{#1}
\DeclareUnicodeCharacter{2212}{\ensuremath{-}}
\AtBeginEnvironment{longtable}{\setlength{\tabcolsep}{4pt}\small}
\setcounter{secnumdepth}{3}
\numberwithin{equation}{chapter}
\floatname{algorithm}{Thuật toán}
\renewcommand{\thealgorithm}{\thechapter.\arabic{algorithm}}
\makeatletter\@addtoreset{algorithm}{chapter}\makeatother
''')
    cover=(original/'cover.tex').read_text(encoding='utf-8-sig')
    for name in ['Nguyễn Văn A','NGUYỄN VĂN A','Nguyen Van A','TS. Nguyễn Văn B','TS. Nguyễn Văn C','Dr. Nguyen Van B','Dr. Nguyen Van C']:
        cover=cover.replace(name,r'\phantom{'+name+'}')
    cover=cover.replace('TIÊU ĐỀ KHOÁ LUẬN TỐT NGHIỆP',title.upper()).replace('THESIS TITLE','A STUDY ON UNSUPERVISED SELF-LEARNING TECHNIQUES FOR HUMAN BEHAVIOR ANALYSIS')
    # Remove the English cover block; keep both official Vietnamese covers.
    english=cover.index('VIETNAM NATIONAL UNIVERSITY')
    cover=cover[:cover.rfind(r'\begin{center}',0,english)]
    write('cover.tex',cover)
    front=json.loads((ROOT/'report/source/2026-10-29_pre-final/front_matter.json').read_text(encoding='utf-8-sig'))
    # The author edited the DOCX after the _work JSON; DOCX is authoritative.
    import zipfile, xml.etree.ElementTree as ET
    docx_path=ROOT/'report/source/2026-10-29_pre-final/Pre_final.docx'
    with zipfile.ZipFile(docx_path) as z:
        document=ET.fromstring(z.read('word/document.xml'))
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    paragraphs=[''.join(t.text or '' for t in p.findall('.//w:t',ns)) for p in document.findall('.//w:body/w:p',ns)]
    summary=paragraphs[paragraphs.index('Tóm tắt')+1]
    front['abstract'],front['keywords']=summary.split('Từ khóa:',1)
    front['abstract']=front['abstract'].strip();front['keywords']=front['keywords'].strip()
    for rel,heading,body in [
        ('chapters/abtract_vi.tex','Tóm tắt',escape(front['abstract'])+r'\par\vspace{1cm}\textbf{Từ khóa:} '+escape(front['keywords'])),
    ]:
        write(rel,r'\begin{center}\textbf{\large '+heading+r'}\end{center}\phantomsection\addcontentsline{toc}{chapter}{'+heading+'}\n'+r'\begin{small}'+body+r'\end{small}'+'\n')
    def front_section(start,end):
        return paragraphs[paragraphs.index(start)+1:paragraphs.index(end)]
    def front_body(items):
        return '\n\n'.join(escape(t).replace('TS. Vũ Thị Hồng Nhạn',r'\underline{\hspace{4cm}}') for t in items if t.strip())
    for rel,heading,items in [
        ('chapters/acknowledgement.tex','Lời cảm ơn',front_section('Lời cảm ơn','Lời cam đoan')),
        ('chapters/assurance.tex','Lời cam đoan',front_section('Lời cam đoan','Tóm tắt'))]:
        write(rel,r'\chapter*{'+heading+r'}\addcontentsline{toc}{chapter}{'+heading+'}\n'+front_body(items))
    ai_text=(ROOT/'report/content/ai-disclosure.md').read_text(encoding='utf-8')
    write('chapters/ai-disclosure.tex',r'\chapter*{Tuyên bố về sự hỗ trợ của AI}\addcontentsline{toc}{chapter}{Tuyên bố về sự hỗ trợ của AI}'+'\n'+pandoc(ai_text))
    rows=[]
    for abbr,full,desc in front['abbreviations']:
        rows.append(escape(abbr)+' & '+escape(full)+' & '+escape(desc)+r' \\')
    write('chapters/glossary.tex',r'''\chapter*{Danh mục các từ viết tắt}
\addcontentsline{toc}{chapter}{Danh mục các từ viết tắt}
\begin{longtable}{p{0.14\linewidth}p{0.40\linewidth}p{0.38\linewidth}}
\toprule Từ viết tắt & Cụm từ đầy đủ & Ý nghĩa / Mô tả \\ \midrule
\endhead
'''+ '\n'.join(rows)+'\n'+r'\bottomrule\end{longtable}'+'\n')
    write('ASSEMBLY_MANIFEST.json',json.dumps(dict(template='Thesis___Template.zip',chapters=audit,original_sty_files=list(original.rglob('*.sty')),authoritative_source=str(docx_path.relative_to(ROOT)),authoritative_source_sha256=hashlib.sha256(docx_path.read_bytes()).hexdigest(),changes=['29 October body; abstract extracted directly from Pre_final.docx','English cover and abstract omitted by author request','content only; no font or style file edits','remove duplicate trailing bibliography style','add support for longtable and generated content','retain blank personal information','four numbered chapters and unnumbered conclusion']),ensure_ascii=False,indent=2,default=str)+'\n')


if __name__=='__main__':main()

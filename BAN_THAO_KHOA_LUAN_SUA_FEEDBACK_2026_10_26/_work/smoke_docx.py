import sys, os
from pathlib import Path
sys.path.insert(0, r'C:\Users\S\AppData\Local\Temp\kltn-docx-deps-20261025')
from docx import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from latex2mathml.converter import convert
import mathml2omml

out=Path(__file__).parent
d=Document()
d.add_heading('Kiểm tra công thức và mục lục',0)
p=d.add_paragraph()
f=OxmlElement('w:fldSimple'); f.set(qn('w:instr'),'TOC \\o "1-3" \\h \\z \\u')
p._p.append(f)
d.add_heading('1 Giới thiệu',1)
d.add_paragraph('Tiếng Việt và các ký hiệu được kiểm tra trước khi dàn trang khóa luận.')
tex=r'2\lambda\delta_d\theta_{dk}^{2}+(\nu_d-2\lambda S_{dk})\theta_{dk}-A_{dk}=0'
x=mathml2omml.convert(convert(tex)).replace('<m:oMath>', '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">',1)
p=d.add_paragraph(); p._p.append(parse_xml(x))
d.save(out/'smoke.docx')
print(x[:180])

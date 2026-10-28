from pathlib import Path
from copy import deepcopy
import runpy
from docx import Document
from docx.shared import Cm,Pt
from docx.oxml.ns import qn
W=Path(__file__).parent
g=runpy.run_path(str(W/'build_docx.py'))
d=Document()
for s in d.sections:
    s.page_width=Cm(21);s.page_height=Cm(29.7);s.left_margin=Cm(3);s.right_margin=Cm(2);s.top_margin=Cm(2.5);s.bottom_margin=Cm(2.5)
d.styles['Normal'].font.name='Times New Roman';d.styles['Normal'].font.size=Pt(13)
samples=[r'\widetilde{g}_{dj}=\log(1+h_{dj})\log\frac{D}{\mathrm{df}_j}',r'q=\min\{\lceil\sqrt{D}\rceil,D-1\}',r'\mathcal{J}(\Theta,\Phi),\mathcal{N}_q(i),\mathcal{O}_d,\mathbb{N}_0',r'\arg\max_k\theta_{dk}',r'\ell_{\*j},\theta_{\*k}',r'\theta_k(\nu)=\begin{cases}\dfrac{2A_k}{\sqrt{u_k^2+4\gamma A_k}+u_k},&u_k\ge0,\\\dfrac{\sqrt{u_k^2+4\gamma A_k}-u_k}{2\gamma},&u_k<0.\end{cases}',r'P=\sum_{i,j}\binom{n_{ij}}{2},\quad M=\binom{n}{2}',r'\mathbb{E}[I(Y;Z)],\boldsymbol{x}_d\in\mathbb{R}^{D\times K}']
for i,tex in enumerate(samples,1):
    p=d.add_paragraph(str(i)+'. ');p.paragraph_format.space_after=Pt(20);p._p.append(g['math'](tex))
d.save(W/'math_probe.docx')

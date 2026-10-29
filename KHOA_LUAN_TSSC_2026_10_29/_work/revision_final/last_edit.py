from pathlib import Path
import re
p=Path(__file__).parent/'revise.py'
s=p.read_text(encoding='utf-8-sig').replace("from PIL import ImageFont","from PIL import ImageFont\nfrom docx import Document")
s=s.replace("if k==44:sh.chart.category_axis.axis_title.text_frame.text='Số phân đoạn m'", """if k==44:
                    chart=sh.chart;chart.category_axis.axis_title.text_frame.text='Số phân đoạn m'
                    chart.value_axis.minimum_scale=0.64;chart.value_axis.maximum_scale=0.74;chart.value_axis.major_unit=0.02
                    chart.category_axis.tick_labels.font.size=Pt(14)
                    chart.value_axis.tick_labels.font.size=Pt(14)
                    for para in chart.category_axis.axis_title.text_frame.paragraphs:
                        para.font.name='Arial';para.font.size=Pt(16)""")
s=s.replace("if k==18:text", """if k==29:text(sl,'D là số clip. Với cột j, h là số lần xuất hiện trong clip đang xét, còn df là số clip có ít nhất một lần xuất hiện ở cột đó.',44,547,1189,97,24,False,BLUE)
        if k==34:text(sl,'Ma trận L là Laplacian chưa chuẩn hóa. Hạng phạt tăng theo trọng số cạnh và bình phương khoảng cách giữa hai phân phối chủ đề.',44,548,1189,97,24,False,BLUE)
        if k==18:text""").replace("Các hàng của Y là tọa độ của từng clip. K-means phân cụm trên các tọa độ này.","U gồm các vectơ riêng ứng với những trị riêng nhỏ nhất của Laplacian chuẩn hóa. Mỗi hàng của Y là tọa độ phổ của một clip.")
s=s.replace("Ví dụ giả định. Cùng một lịch tắt thiết bị dẫn đến hai kết quả khi địa điểm làm việc thay đổi.","Trong tình huống giả định này, lịch tắt đèn và điều hòa vẫn giữ nguyên khi người ở chuyển sang làm việc tại nhà.")
s=s.replace("prs.core_properties.title=rows[1]['title']", """# Keep references usable in both the projected PDF and the editable deck.
refs={}
for para in Document(PROJECT/'Pre_final.docx').paragraphs:
    matched=re.match(r'^\\[(\\d+)\\] (.*)',para.text)
    if matched:refs[int(matched.group(1))]=matched.group(2)
author={1:'P. Duckworth (2017)',2:'S.-L. Chua và cộng sự (2022)',3:'S. Sarfraz và cộng sự (2021)',4:'S. Kumar và cộng sự (2022)',5:'M. Xu và S. Gould (2024)',6:'E. Bueno-Benito và M. Dimiccoli (2025)',7:'L. Lin và cộng sự (2023)',8:'D. M. Blei và cộng sự (2003)',14:'P. Duckworth và cộng sự (2016)',15:'A. Rosenberg và J. Hirschberg (2007)',16:'L. Hubert và P. Arabie (1985)',17:'N. X. Vinh và cộng sự (2010)'}
forix=[([1,2,3,4,5,6,7],'Tài liệu tham khảo về phân tích hoạt động'),([8,14,15,16,17],'Tài liệu tham khảo về LDA, dữ liệu và đánh giá')]
for j,(nums,ttl) in enumerate(forix):
    sl=prs.slides.add_slide(prs.slide_layouts[6]);clear(sl);bg(sl)
    gap=72 if j==0 else 90
    for pos,n in enumerate(nums):
        y=143+pos*gap
        citation=refs[n];pub=re.search('‘(.+?)’',citation).group(1).rstrip(',')
        rect(sl,44,y,1190,1,LINE)
        text(sl,'['+str(n)+']',46,y+13,53,40,20,True,TEAL)
        text(sl,author[n],107,y+12,400,60,22,True,BLUE)
        titlebox=text(sl,pub,525,y+11,708,gap-9,22)
        links=re.findall(r'https?://\\S+',citation)
        if links:
            for para in titlebox.text_frame.paragraphs:
                for run in para.runs: run.hyperlink.address=links[-1]
    header(sl,ttl,'PL '+str(len(extra)+j+1),'Số thứ tự tài liệu theo danh mục của khóa luận.')
    note(sl,'\\n\\n'.join(refs[n] for n in nums),'Danh mục tài liệu tham khảo của khóa luận.')
prs.core_properties.title=rows[1]['title']""")
p.write_text(s,encoding='utf8')

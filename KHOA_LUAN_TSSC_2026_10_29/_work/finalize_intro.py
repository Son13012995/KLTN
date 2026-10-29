from pathlib import Path
import json,hashlib
w=Path(__file__).parent
fm=json.loads((w/'front_matter.json').read_text(encoding='utf8'))
fm['abstract']=fm['abstract'].replace('Trên 493 clip thuộc 11 lớp tham chiếu,','Trên 493 clip thuộc 11 lớp tham chiếu trong khu bếp của Đại học Leeds,')
fm['abstract']=fm['abstract'].replace('Đánh giá ngoại tuyến cho thấy giá trị của vị trí thời gian đối với việc học nhóm không dùng nhãn hành vi. Khả năng tự thích nghi trực tuyến khi môi trường thay đổi chưa được kiểm chứng.','Đánh giá giới hạn ở phân cụm ngoại tuyến, chưa kiểm chứng khả năng tự thích nghi khi môi trường thay đổi. Kết quả cho thấy giá trị của vị trí thời gian đối với việc học nhóm không dùng nhãn hành vi.')
assert 250<=len(fm['abstract'].split())<=300
(w/'front_matter.json').write_text(json.dumps(fm,ensure_ascii=False,indent=2),encoding='utf8')
record=json.loads((w/'POLISH_RECORD.json').read_text(encoding='utf8'))
record.update(abstract_words_after=len(fm['abstract'].split()),chapter1_words_after=len((w/'chuong1.md').read_text(encoding='utf8').split()))
old=w.parent.parent/'KHOA_LUAN_TSSC_2026_10_28/_work'
record['unchanged_chapter_hashes']={}
for i in range(2,6):
    name=f'chuong{i}.md'
    a,b=(w/name).read_bytes(),(old/name).read_bytes()
    assert a==b,name
    record['unchanged_chapter_hashes'][name]=hashlib.sha256(a).hexdigest()
(w/'POLISH_RECORD.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(record,ensure_ascii=False,indent=2))

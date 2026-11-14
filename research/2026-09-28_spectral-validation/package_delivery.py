"""Assemble a portable reporting bundle without copying original research data."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import csv
import hashlib
import json
from pathlib import Path
import shutil
import zipfile
from datetime import datetime, timezone
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'outputs/v1'
DEST=ROOT.parents[1]/'archive/progress-reports/08_V7_2017'
def read(p):return _layout_json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

summary=read(OUT/'summary.json')
tables=DEST/'BANG_SO_LIEU';tables.mkdir(exist_ok=True)
proof=DEST/'KIEM_CHUNG';proof.mkdir(exist_ok=True)
for name in ['full_cohort_runs.csv','temporal_runs.csv','robot_runs.csv','robot_day_runs.csv','robot_predictions.csv']:
    shutil.copy2(OUT/name,tables/name)
for section in ['full_cohort','temporal_weighted','robot','robot_changed']:
    records=[]
    for method,metrics in summary[section].items():
        for metric,values in metrics.items():
            records.append(dict(method=method,metric=metric,**values))
    with (tables/(section+'_summary.csv')).open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=['method','metric','mean','sd','n']);w.writeheader();w.writerows(records)
for name in ['verification.json','registration.json','summary.json','splits.json']:
    shutil.copy2(OUT/name,proof/name)
for name in ['protocol.json','sources.json']:
    shutil.copy2(ROOT/name,proof/name)
shutil.copy2(ROOT/'private/slides/validation-latest.json',proof/'slide_validation.json')
shutil.copy2(ROOT/'README.md',DEST/'HUONG_DAN_TAI_CHAY.md')

guide='''# Bộ báo cáo V7–2017 tối 11/10/2026

1. Trình chiếu `TRINH_BAY_V7_2017.pptx` (10 slide).
2. Gửi/đọc `BAO_CAO_V7_2017.pdf` (6 trang); bản Markdown chứa đường dẫn nguồn.
3. Mở `DEMO_QUAN_SAT.html` bằng Chrome hoặc Edge: file chạy ngoại tuyến, không cần cài đặt. Bấm “Ví dụ thành công” hoặc “Ví dụ thất bại”, đến mốc 50% rồi phát phần sau. Demo phát lại dự đoán đã lưu, không huấn luyện lại trong trình duyệt.
4. Nếu không mở được demo, dùng `DEMO_THANH_CONG.jpg`, `DEMO_THAT_BAI.jpg` và slide 8.
5. Tập trình bày theo `KICH_BAN_VA_QA.md`, khoảng 7–10 phút.

## Những con số phải nhớ

| Phép đo | Kết quả | Điều được phép kết luận |
| --- | --- | --- |
| V-measure trên 493 clip | V7–2017 0,68146; LDA 0,61921; PCA 0,68817 | Cao hơn LDA trong cùng phép đo; chưa cao nhất |
| V-measure ngày tiếp theo | Cố định 0,59215; cập nhật 0,58680 | Học lại được, nhưng cập nhật chưa làm điểm tăng |
| Độ phủ frame tương lai | V7 54,4%; vùng hiện tại 69,9% | Có sử dụng đầu ra học được; chưa chứng minh lợi ích robot |
| Kiểm chứng | 175 mô hình; 17.200 dự đoán; tất cả kiểm tra bắt buộc đạt | Có bằng chứng có thể truy lại |

V-measure không phải tỷ lệ nhận dạng đúng. Điểm 0,69794 của V7 dùng QR là kết quả khác. Các phép đo là kiểm chứng hồi cứu tại cùng môi trường, không phải xác nhận trên người/môi trường mới.

## Đề nghị nói với cô

“Em đề nghị chốt phạm vi hệ thống và phần đóng góp thực nghiệm: học không nhãn, tự học lại theo lô và mô phỏng robot chọn vùng quan sát. Kết quả phân cụm cao hơn LDA trong điều kiện đã đo; cập nhật chưa làm điểm tăng và chính sách quan sát còn thua đối chứng vùng hiện tại. Em xin cô đánh giá phạm vi này có phù hợp yêu cầu khóa luận, và phần nào cần bổ sung.”

## Hồ sơ số liệu và tái chạy

`BANG_SO_LIEU` chứa số liệu từng seed/ngày, dự đoán từng clip và bảng trung bình ± độ lệch chuẩn. `robot_changed_summary.csv` tách 42 clip đổi vùng; nhóm này được xác định bằng kết quả hình học nửa sau để phân tích, không dùng làm tiêu chí chọn dữ liệu lúc dự đoán.

`KIEM_CHUNG` chứa cấu hình, nguồn, chia train/test, kết quả kiểm tra và tóm tắt số liệu. `MA_NGUON_NGHIEN_CUU.zip` chứa code nghiên cứu, không chứa dữ liệu gốc hay toàn bộ mô hình.

Code và toàn bộ mô hình/dự đoán đã lưu tại `D:/KLTN/research/2026-09-28_spectral-validation`; dữ liệu nguồn tại `D:/KLTN/research/2026-09-07_duckworth-reproduction`. Hướng dẫn trong `HUONG_DAN_TAI_CHAY.md` phải chạy từ thư mục code nghiên cứu, không phải thư mục báo cáo. Gói này chưa phải môi trường tái lập độc lập trên máy khác; phiên bản thư viện và đường dẫn nguồn được ghi trong registration.json.

Toàn bộ tài liệu cũ và dữ liệu nguồn được giữ nguyên. `DELIVERY_MANIFEST.json` lưu SHA-256 các file bàn giao; không dùng manifest như bằng chứng rằng giả thuyết nghiên cứu đã thành công.
'''
(DEST/'BAT_DAU_O_DAY.md').write_text(guide,encoding='utf-8')

source_names=['pipeline.py','score.py','verify.py','test_pipeline.py','build_demo.py','demo_template.html','protocol.json','sources.json','README.md']
with zipfile.ZipFile(DEST/'MA_NGUON_NGHIEN_CUU.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name in source_names:z.write(ROOT/name,'research/2026-09-28_spectral-validation/'+name)

assert len(PdfReader(DEST/'BAO_CAO_V7_2017.pdf').pages)==6
validation=read(proof/'slide_validation.json')
assert validation['packageIntegrity']['status']=='pass'
assert validation['packageIntegrity']['slide_count']==10
assert validation['firstPartyImport']['passed']
assert sha(DEST/'TRINH_BAY_V7_2017.pptx')==validation['finalSha256']
assert read(proof/'verification.json')['passed']
qa={'report_pages':6,'slides':10,'all_pdf_pages_visually_reviewed':True,
    'all_slide_renders_visually_reviewed':True,'chart_value_axis':[0,1],
    'pptx_structure_layout_native_chart_and_table_checks':'passed',
    'native_powerpoint_execution_tested':False,
    'browser_checks':['success and failure examples','midpoint prediction before suffix truth',
      'fixed and updated selectors','current-region baseline selector','playback reaches end','no console errors'],
    'browser':'Codex in-app Chromium browser on localhost',
    'demo_type':'offline self-contained HTML replay of saved real-data predictions',
    'checked_utc':datetime.now(timezone.utc).isoformat()}
write(proof/'delivery_qa.json',qa)

# Include exact current study code and empirical outputs, excluding renderer dependencies.
files=list(ROOT.glob('*'))+list(OUT.rglob('*'))
write(OUT/'evidence_manifest.json',{f.relative_to(ROOT).as_posix():sha(f) for f in files
    if f.is_file() and f.suffix in ['.py','.json','.npz','.joblib','.csv'] and f.name!='evidence_manifest.json'})
shutil.copy2(OUT/'evidence_manifest.json',proof/'evidence_manifest.json')
files=[f for f in DEST.rglob('*') if f.is_file() and f.name!='DELIVERY_MANIFEST.json']
write(DEST/'DELIVERY_MANIFEST.json',{f.relative_to(DEST).as_posix():sha(f) for f in files})
bundle=DEST.parent/'BO_BAO_CAO_V7_2017_2026_10_11.zip'
with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in sorted(DEST.rglob('*')):
        if f.is_file():z.write(f,'08_V7_2017/'+f.relative_to(DEST).as_posix())
with zipfile.ZipFile(bundle) as z:assert z.testzip() is None
print(json.dumps({'bundle':str(bundle),'bytes':bundle.stat().st_size,'files':len(files)+1,'qa':qa},ensure_ascii=False,indent=2))

"""Inventory every local file without following symlinks/junctions or changing research files."""
from __future__ import annotations
import ast
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import stat

ROOT = Path(__file__).resolve().parents[1]
DEST = Path(__file__).resolve().parent
DATE = '2026-10-25'
CHAPTERS = {
    'graph_topic_duration_study': 'Chương 3–4; Phụ lục B–D',
    'final_temporal_study': 'Chương 3.3.1, 4.4.6; Phụ lục C',
    'soft_gaussian_centroid_study': 'Chương 4: PAM/Gaussian; Phụ lục C',
    'spectral_soft_transfer_study': 'Chương 4: chẩn đoán chuyển ngày; Phụ lục C',
    'duckworth_reproduction': 'Chương 2–4; Phụ lục A,D,E',
    'v7_pre2018_validation': 'Chương 2–3: đồ thị; Chương 4 đối chứng',
    'classical_sequence_study': 'Chương 4 đối chứng; Phụ lục E',
    'adaptive_graphlet_study': 'Phụ lục E; thảo luận lựa chọn',
    'leeds_representation_study': 'Chương 2/4 đối chứng chọn lọc; Phụ lục E',
    'cross_day_generalization': 'Chương 4: giao thức chuyển ngày; Phụ lục E',
    'hybrid_phase3_study': 'Chương 4: độ bền chuyển ngày; Phụ lục E',
    'history_transition_study': 'Phụ lục E; giới hạn học liên tục',
    'v8_predictive_structure': 'Phụ lục E; không nhập Brier vào bảng V',
    'lp_mine_reproduction': 'Chương 2 chọn nền tảng; Phụ lục E',
    'demonstrations': 'Ví dụ giảng giải; không là kết quả benchmark',
    'part1': 'Chương 2–4: nguồn Duckworth',
    'part2': 'Chương 2: LP-Mine/Rashidi',
    'Part 3': 'Yêu cầu và mẫu trình bày',
    'KHUNG_KHOA_LUAN_2026_10_22': 'Khung toàn văn; ghi chú sinh viên',
    'BAO_CAO_CHO_CO': 'Chương 2–4 và hồ sơ báo cáo lịch sử',
    'tools': 'Hỗ trợ kiểm tra/trình bày',
    'QUAN_LY_DU_AN': 'Quản lý tệp; không phải đóng góp phương pháp',
    'thesis_protocol': 'Giao thức chạy/tái lập; Phụ lục D',
}
DEPENDENCY_PARTS = {'node_modules', '_runtime', '_plot_runtime', 'python_deps', '.deps'}
CODE_SUFFIX = {'.py','.ps1','.mjs','.cjs','.js','.jsx','.ts','.tsx','.sh','.bat','.cmd'}
DOC_SUFFIX = {'.md','.pdf','.docx','.pptx','.html','.htm','.txt','.rst','.tex','.bib'}
RESULT_SUFFIX = {'.npz','.npy','.joblib','.pkl','.pickle','.pt','.pth','.ckpt'}

def short(text, limit=200):
    return re.sub(r'\s+', ' ', str(text)).strip()[:limit]

def classify(rel: str):
    parts = rel.split('/')
    lower = [p.lower() for p in parts]
    name = parts[-1]
    low = name.lower()
    suffix = Path(name).suffix.lower()
    branch = parts[0] if len(parts)>1 else '(gốc)'
    chapter = CHAPTERS.get(branch,'Không đưa thân bài')
    runtime = 'Không cần chạy'
    if low in {'.gitignore','.gitattributes'}:
        return ('version_control_config','Quy tắc theo dõi/loại trừ và thuộc tính tệp của kho mã','Giữ cùng dự án; không coi là dữ liệu nghiên cứu','Không trình bày','Hỗ trợ quản lý mã nguồn','Git')
    if '.git' in lower:
        return ('git', 'Lịch sử phiên bản và cấu hình kho', 'Giữ hệ thống phiên bản; không dọn thủ công', 'Không trình bày', 'Không đưa thân bài', 'Git')
    if any(p.startswith('.venv') or p in DEPENDENCY_PARTS for p in lower):
        role = 'Thư viện/môi trường cài sẵn; không phải mã phương pháp tự viết'
        return ('dependency',role,'Giữ tới khi môi trường mới và kiểm tra tái lập đã qua; có thể cài lại sau','Không trình bày',chapter,'Python hoặc Node theo môi trường')
    if '__pycache__' in lower or suffix in {'.pyc','.pyo','.nbc','.nbi'}:
        return ('cache_generated','Bytecode/cache biên dịch Python/Numba; tái tạo được','Ứng viên dọn sau; không xóa trong lần kiểm kê','Không trình bày',chapter,'Tự tạo khi chạy Python/Numba')
    if branch=='thesis_protocol':
        if len(parts)>1 and parts[1] in {'cache','_cache','numba','numba_cache'}:
            return ('cache_generated','Cache runtime của protocol mới; có thể tái tạo','Ứng viên dọn sau khi ngừng process; không xóa trong lần kiểm kê','Không trình bày',chapter,'Python/Numba')
        if len(parts)>1 and parts[1] in {'results','environment'}:
            return ('protocol_run_evidence','Kết quả/log mới của protocol thống nhất; tách khỏi bằng chứng lịch sử','Giữ để biết máy/lượt chạy nào đã được kiểm tra','Phụ lục tái lập; không thay số lịch sử',chapter,'Python hoặc PowerShell tương ứng')
        return ('experiment_protocol','Điểm điều phối và cấu hình môi trường cho các thực nghiệm trình bày','Giữ làm giao thức vận hành thống nhất','Hướng dẫn tái lập/phụ lục D',chapter,'Python 3.12; setup PowerShell dùng winget khi thiếu')
    if branch=='.vscode' or rel in {'CHAY_THUC_NGHIEM.py','PROTOCOL_THUC_NGHIEM.md'}:
        return ('experiment_protocol','Điểm vào/hướng dẫn chạy thống nhất hoặc thiết lập Run trong VS Code','Giữ để chạy và tái lập theo mục khóa luận','Hướng dẫn tái lập/phụ lục D','Giao thức chạy/tái lập; Phụ lục D','VS Code/Python; PowerShell để thiết lập')
    if any(p in {'reference','vendor','author_code'} for p in lower):
        return ('reference_code','Mã/tài nguyên tác giả hoặc thư viện kế thừa; cần provenance và giấy phép','Giữ để truy vết/tái lập; không coi là mã đóng góp mới','Dẫn nguồn chọn lọc',chapter,'Python/ROS/C++ lịch sử tùy nguồn; không tự chạy toàn bộ')
    if branch == 'Part 3':
        return ('requirements_template','Yêu cầu giảng viên hoặc khóa luận mẫu; tài liệu định hướng','Giữ nguyên; mẫu không tự thay quy định hiện hành','Dùng định hướng; không chép vào thân bài',chapter,runtime)
    if branch == 'QUAN_LY_DU_AN':
        return ('management','Bảng kiểm kê, quy tắc phân vai trò hoặc hồ sơ môi trường mới','Giữ làm chỉ dẫn vận hành; có thể tạo lại kiểm kê','Không cần trình bày phương pháp',chapter,'Python chuẩn cho kiểm kê; CSV mở bằng VS Code/Excel')
    if branch.startswith('.chart-data-'):
        return ('presentation_temp','Dữ liệu/đầu ra tạm của công cụ vẽ biểu đồ','Ứng viên dọn sau khi đối chiếu hình/bảng nguồn; chưa xóa','Không trình bày',chapter,runtime)
    if branch == '.report_validation_20261017':
        return ('validation_history','Bằng chứng kiểm tra bản báo cáo 17/10; lịch sử trình bày','Lưu trữ hồ sơ; không là đầu vào TriG-LDA','Không đưa thân bài',chapter,runtime)
    if 'archive' in lower or any(p.startswith('outputs_development') or p.startswith('outputs_confirmation') for p in lower):
        return ('archive_history','Nhánh/thí nghiệm lịch sử hoặc đề xuất đã thay; giữ để giải thích quyết định','Lưu trữ; đối chiếu nghiên cứu cũ trước khi dọn','Chỉ phụ lục nếu liên quan',chapter,'Runtime nhánh lịch sử')
    if 'raw' in lower or suffix in {'.zip','.7z','.tar','.gz','.tgz'} and not any(p=='outputs' for p in lower):
        return ('raw_data','Dữ liệu gốc/nhãn/nguồn tải; là nền kiểm chứng và tái lập','Giữ bắt buộc; không chỉnh hoặc xóa để làm đẹp kết quả','Thống kê và dẫn nguồn; không in toàn bộ',chapter,'Đọc bởi tiền xử lý; không là script chạy')
    if any(p=='cache' or p.startswith('cache_') for p in lower):
        return ('derived_data_cache','Dữ liệu dẫn xuất/cache; có thể là đầu vào đóng băng của nhiều nhánh','Giữ bắt buộc nếu được hash/đọc bởi pipeline; không gọi là file rác','Mô tả cách tạo; không đưa mọi file',chapter,'Python runtime nghiên cứu')
    if branch in {'part1','part2'}:
        if suffix=='.pdf':
            return ('source_paper','Tài liệu học thuật gốc đã được giao','Giữ để trích dẫn/đối chiếu; không đổi tên nội dung','Dẫn nguồn Chương 2',chapter,runtime)
        return ('source_notes','Ghi chú/trích xuất/trang minh họa từ tài liệu nguồn','Giữ ghi chú có giá trị; trang render có thể tái tạo sau','Khảo sát hoặc ví dụ chọn lọc',chapter,runtime)
    if branch=='KHUNG_KHOA_LUAN_2026_10_22':
        if '_work' in lower:
            return ('outline_work','Hồ sơ kiểm tra, trích PDF, bản render và mã dựng bộ khung','Lưu hồ sơ kiểm chứng; bản render có thể tái tạo; không sửa kết quả nghiên cứu','Không đưa thân bài trừ hình chọn lọc',chapter,'Python/Node cho tiện ích tương ứng')
        if suffix in {'.svg','.png'}:
            return ('figure','Sơ đồ phương pháp/kịch bản dùng trong khung','Giữ bản chỉnh sửa; hình cần sửa theo ghi chú sinh viên khi viết','Hình Chương 1/3 sau biên tập',chapter,runtime)
        return ('outline','Khung, ghi chú sinh viên, bản đọc ngoại tuyến hoặc hồ sơ tiếp quản','Giữ bắt buộc; đọc ghi chú sinh viên cùng đề cương','Làm khung viết; chưa phải toàn văn',chapter,'HTML mở offline; Markdown không cần runtime')
    if 'report-app' in lower:
        if 'dist' in lower or '.data-app-offline' in lower:
            return ('presentation_build','Bản build trang báo cáo lịch sử; trình bày lại số đã có','Giữ bản xem nếu còn dùng; build phụ có thể tái tạo sau','Không phải thí nghiệm hoặc mã mô hình',chapter,'Trình duyệt; build cần công cụ Data App theo AGENTS')
        return ('presentation_app_source','Mã/tài nguyên trang báo cáo; có runtime bảo vệ theo AGENTS','Giữ nếu muốn chỉnh báo cáo; không sửa/xóa hạ tầng bảo vệ','Không phải mã mô hình nghiên cứu',chapter,'Node/công cụ Data App theo AGENTS; xem build bằng trình duyệt')
    if branch=='v8_predictive_structure' and (any(p.startswith('cad120_investigation_') for p in lower) or 'references' in lower) and suffix in {'.json','.body','.headers','.log'}:
        return ('source_acquisition_history','Hồ sơ tìm/kiểm tra nguồn CAD-120: trạng thái tải, HTTP/DNS và phản hồi máy chủ; không phải bộ dữ liệu đã xác minh','Lưu trữ để chứng minh giới hạn nguồn và việc chưa đánh giá CAD-120','Chỉ nêu giới hạn nguồn khi cần; không dùng như kết quả benchmark',chapter,'Đọc văn bản/JSON; không tự tải lại URL đã lưu')
    if suffix=='.log':
        return ('execution_log','Nhật ký chạy, chấm điểm, kiểm thử, xuất hoặc dựng báo cáo của nhánh tương ứng','Giữ để truy vết lỗi/cách chạy/thời gian; lưu trữ log cũ thay vì chép vào toàn văn','Không in toàn bộ log; chỉ dẫn bằng chứng cần thiết',chapter,'Xem trực tiếp; không thực thi nội dung log')
    if 'bang_so_lieu' in lower and suffix in {'.csv','.json'}:
        return ('report_result_copy','Bảng số liệu được đóng gói kèm báo cáo lịch sử; đối chiếu với kết quả ở nhánh nghiên cứu nguồn','Giữ cùng báo cáo hoặc lưu trữ; chỉ dọn bản sao sau khi kiểm tra liên kết và nguồn chuẩn','Chọn bảng đúng giao thức; không trộn số V7/robot với TriG-LDA',chapter,'CSV/JSON đọc trực tiếp; không phải bộ học')
    if ('kiem_chung' in lower or '/private/slides/' in rel.lower() or low.replace('-','_').startswith('delivery_check')) and suffix in {'.json','.ndjson'}:
        return ('validation_history','Biên bản kiểm tra/bàn giao slide hoặc báo cáo lịch sử; gồm layout, số trang, receipt hay nguồn dùng','Lưu trữ cùng bản báo cáo liên quan; không là đầu vào huấn luyện','Không đưa thân bài; dẫn hồ sơ nếu cần',chapter,'Đọc JSON/NDJSON; không thực thi')
    if low in {'sources.json','source_checks.json','source_checks_complete.json'}:
        return ('provenance','Danh mục nguồn và kết quả kiểm tra nguồn phục vụ báo cáo/tái lập','Giữ để truy vết tài liệu, dữ liệu và điều kiện nguồn','Trích nguồn chọn lọc; không in mọi dòng',chapter,'Đọc JSON')
    if branch=='BAO_CAO_CHO_CO' and '_build' in lower and suffix in {'.json','.ndjson','.csv','.body'}:
        return ('presentation_build','Dữ liệu dựng/kiểm tra báo cáo: trích trang PDF, nội dung slide, kiểm tra liên kết hoặc đối chiếu số','Lưu hồ sơ kiểm tra; có thể tạo lại khi còn mã dựng và nguồn; không xóa nguồn chuẩn','Không phải thực nghiệm học mô hình; không đưa toàn bộ vào thân bài',chapter,'Python/Node của tiện ích dựng báo cáo')
    if suffix=='.json' and (low in {'demo_data.json','slide_data.json','slides.json','followup_narrative.json','reviewed_followup.json','reviewed_report.json'} or branch=='BAO_CAO_CHO_CO' and 'source' in lower):
        return ('presentation_data','Nội dung/dữ liệu đã tổng hợp để dựng slide, demo hoặc trang đọc báo cáo; không phải mô hình hay quan sát gốc','Giữ nếu bản trình bày còn dùng; có thể tạo lại từ số liệu và mã dựng khi đã đối chiếu nguồn','Chỉ dùng hình/bảng/nội dung được chọn; không dùng bản đóng gói thay bảng kết quả gốc',chapter,'Đọc bởi công cụ dựng/trình duyệt; không tự fit mô hình')
    if suffix in {'.png','.svg','.jpg','.jpeg','.gif','.webp','.mp4'}:
        return ('figure','Hình/biểu đồ/minh họa hoặc ảnh kiểm tra','Giữ hình nguồn chính; bản render kiểm tra có thể lưu trữ/tạo lại','Chọn hình theo danh mục khung; không đưa mọi ảnh',chapter,runtime)
    if low in {'registration.json','source_manifest.json','artifact_hashes.json','evidence_manifest.json','delivery_manifest.json'} or any(s in low for s in ['verification','manifest','registration','audit','integrity','portability','hashes','training_complete','robustness_complete','execution_equivalence']):
        return ('provenance','Giao thức/hash/nguồn gốc/bằng chứng kiểm chứng hoặc hoàn thành','Giữ bắt buộc; không ghi đè bằng lượt chạy mới','Dẫn bằng chứng ở Chương 4/phụ lục; không in mọi dòng',chapter,'Đọc/kiểm tra bằng Python; tên .py tương ứng có thể tạo hồ sơ')
    if low in {'protocol.json','nonlinear_protocol.json','v7_update_protocol.json','incremental_decoder_protocol.json'} or 'plan' in low or low=='splits.json' or 'config' in lower or 'configs' in lower:
        return ('protocol_config','Thiết kế thí nghiệm, siêu tham số, chia tập hoặc kế hoạch đã khóa','Giữ bắt buộc; thay đổi phải sang phiên bản thí nghiệm riêng','Bảng cấu hình/chia tập Chương 4; chi tiết phụ lục',chapter,'Đọc bởi Python runner của nhánh')
    if suffix in RESULT_SUFFIX:
        return ('model_or_matrix','Mô hình, phân phối/đặc trưng hoặc dự đoán nhị phân đã lưu','Giữ bắt buộc cho phát lại/tái lập; file trùng hash chưa đủ căn cứ xóa','Báo kích thước/đầu ra; không trình bày toàn bộ tệp',chapter,'Python; joblib/pickle chỉ nạp artifact nội bộ đáng tin')
    if 'outputs' in lower or any(p.startswith('outputs_') for p in lower):
        if suffix in {'.csv','.json','.jsonl','.log','.gz'}:
            return ('result','Kết quả từng lượt, dự đoán, chẩn đoán, timing hoặc log nghiên cứu','Giữ kết quả/hồ sơ kể cả âm; không dùng đợt mới ghi đè','Bảng chọn lọc đúng cohort/seed/metric; toàn bộ ở phụ lục',chapter,'Python đọc để tổng hợp; CSV/JSON xem trực tiếp')
        return ('result_support','Tệp phụ trợ kết quả; kiểm tra quan hệ với manifest trước khi dọn','Giữ/lưu trữ tới khi xác minh phụ thuộc','Không cần trình bày toàn bộ',chapter,'Theo phần mở rộng')
    if suffix in CODE_SUFFIX:
        runtime = 'Python' if suffix=='.py' else 'PowerShell' if suffix=='.ps1' else 'Node/JavaScript' if suffix in {'.mjs','.cjs','.js','.jsx','.ts','.tsx'} else 'Shell tương ứng'
        if low.startswith(('test','verify','audit','check')) or '/tests' in rel:
            return ('test_verification_code','Kiểm thử/bộ kiểm chứng; xác nhận bất biến, tính đúng và bằng chứng','Giữ để kiểm tra; không coi là thuật toán đề xuất','Mô tả kiểm chứng Chương 4/phụ lục',chapter,runtime)
        if any(s in low for s in ['report','plot','render','build','present','slide','demo']):
            return ('presentation_code','Dựng báo cáo/hình/demo từ nguồn; không thay cho fit mô hình','Giữ nguồn nếu cần tái tạo trình bày; phân biệt demo với benchmark','Hình/bảng chọn lọc; mã không cần in toàn bộ',chapter,runtime)
        return ('research_code','Mã phương pháp/tiền xử lý/chạy/chấm/xuất mô hình; xem mô tả từng file','Giữ mã và phụ thuộc; không sửa nguồn đã khóa để chạy kết quả cũ','Mô tả thuật toán Chương 3, cấu hình Chương 4; code phụ lục',chapter,runtime)
    if low.startswith(('requirements','package','pnpm','yarn')) or suffix in {'.toml','.lock','.yaml','.yml','.ini','.cfg'}:
        return ('environment_config','Phiên bản thư viện/cấu hình công cụ hoặc môi trường','Giữ để dựng môi trường tương ứng','Bảng môi trường chọn lọc; không đưa toàn bộ lockfile',chapter,'Python/Node/công cụ tương ứng')
    if suffix in DOC_SUFFIX:
        return ('documentation','Hướng dẫn/giải thích/báo cáo; kiểm tra mốc thời gian trước khi dùng','Giữ tài liệu nguồn; báo cáo cũ lưu trữ thay vì chép vào toàn văn','Chọn nội dung theo RQ; không liệt kê nhật ký mọi nhánh',chapter,runtime)
    if suffix in {'.exe','.dll','.pyd','.lib','.a','.so','.wasm'}:
        return ('runtime_binary','Thành phần runtime/nhị phân; không phải văn bản khóa luận','Giữ đến khi xác minh môi trường thay thế; có thể cài lại theo nguồn','Không trình bày',chapter,'Runtime tương ứng')
    return ('other_support','Tệp hỗ trợ chưa phân loại sâu; xem tên/nguồn trước khi quyết định','Giữ chờ xem xét; không tự xóa','Không mặc định đưa thân bài',chapter,runtime)

def read_owned(path, row):
    """Read all owned source/doc/config text statically, never execute it."""
    suffix = path.suffix.lower()
    if row['category'] in {'dependency','reference_code','git','raw_data','derived_data_cache','model_or_matrix','cache_generated','runtime_binary','presentation_build','result_support'}:
        return None
    if suffix not in CODE_SUFFIX | {'.md','.json','.toml','.yaml','.yml','.ini','.cfg','.lock','.txt','.rst','.tex','.bib','.csv','.log','.body','.ndjson'} or row['bytes']>5_000_000:
        return None
    try:
        text = path.read_text(encoding='utf-8-sig')
    except (OSError,UnicodeError):
        return None
    info = {'path':row['path'], 'text_chars':len(text), 'headings':[], 'definitions':[], 'imports':[], 'old_path_mentions':0}
    info['old_path_mentions'] = len(re.findall(r'(?:D:[/\\]KLTN|C:[/\\]Users[/\\]sorry)',text,re.I))
    if suffix=='.py':
        try:
            tree=ast.parse(text)
            doc=ast.get_docstring(tree)
            info['docstring']=doc or ''
            info['definitions']=[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
            info['imports']=sorted({a.name for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names} | {n.module or '' for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)})
            row['purpose_detail']=short(doc) if doc else 'Định nghĩa chính: '+', '.join(info['definitions'][:12])
            info['syntax']='valid'
        except SyntaxError as e:
            info['syntax']='invalid_or_legacy'; info['syntax_detail']=str(e)
    elif suffix in {'.md','.rst','.tex'}:
        info['headings']=re.findall(r'^#{1,4}\s+(.+)$',text,re.M)
        lines=[l.strip() for l in text.splitlines() if l.strip() and not l.startswith(('#','---','```','|','!['))]
        row['purpose_detail']=short((info['headings'][0]+': ' if info['headings'] else '')+(lines[0] if lines else ''))
    elif suffix=='.json':
        try:
            value=json.loads(text)
            info['json_type']=type(value).__name__
            info['json_keys']=list(value.keys())[:30] if isinstance(value,dict) else []
            row['purpose_detail']='Trường chính: '+', '.join(info['json_keys']) if info['json_keys'] else f'Dữ liệu JSON dạng {info["json_type"]}'
        except json.JSONDecodeError:
            pass
    else:
        row['purpose_detail']=short(next((l for l in text.splitlines() if l.strip()),''))
    row['content_review']='Đã đọc tĩnh toàn văn (tự động: cấu trúc/nội dung/đường dẫn); không phải kiểm toán từng dòng'
    return info

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for b in iter(lambda:stream.read(2**20),b''): h.update(b)
    return h.hexdigest()

def keep_code(category):
    if category in {'cache_generated','presentation_temp'}:return 'CO_THE_TAI_TAO'
    if category in {'archive_history','validation_history','source_acquisition_history'}:return 'LUU_TRU'
    if category in {'dependency','runtime_binary','presentation_build'}:return 'GIU_TOI_KHI_THAY_THE'
    if category in {'other_support','result_support'}:return 'GIU_CHO_XEM_XET'
    return 'GIU_NGUON_VA_BANG_CHUNG'

def presentation_code(category):
    if category in {'git','dependency','runtime_binary','cache_generated','presentation_temp','validation_history','management','outline_work','other_support','result_support','presentation_app_source','presentation_build','execution_log','presentation_data','source_acquisition_history'}:return 'KHONG_THAN_BAI'
    if category in {'archive_history'}:return 'PHU_LUC_CHON_LOC'
    if category in {'raw_data','model_or_matrix','derived_data_cache'}:return 'MO_TA_KHONG_IN_TEP'
    return 'CHON_LOC_THEO_KHUNG'

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--refresh-metadata',action='store_true',help='Reuse content index/hash from prior inventory; rescan every path/size and index new project text.')
    args=parser.parse_args()
    DEST.mkdir(parents=True,exist_ok=True)
    started_utc=datetime.now(timezone.utc).isoformat()
    previous_rows={}; previous_index={}
    if args.refresh_metadata and (DEST/'DANH_MUC_TEP.csv').exists():
        with (DEST/'DANH_MUC_TEP.csv').open(encoding='utf-8-sig',newline='') as stream:
            for item in csv.DictReader(stream):
                if item.get('content_review','').startswith('Đã đọc') or item.get('reviewed')=='text_static' or item.get('sha256_targeted'):
                    previous_rows[item['path']]=item
        previous_index={item['path']:item for item in json.loads((DEST/'CHI_MUC_NOI_DUNG.json').read_text(encoding='utf-8'))}
    rows=[]; boundaries=[]; errors=[]; source_index=[]; by_size=defaultdict(list)
    for dirname,dirs,files in os.walk(ROOT,followlinks=False,onerror=lambda e:errors.append(str(e))):
        folder=Path(dirname)
        for d in list(dirs):
            p=folder/d
            try:
                attr=p.lstat()
                reparse=bool(getattr(attr,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
                if p.is_symlink() or reparse:
                    dirs.remove(d);boundaries.append({'path':p.relative_to(ROOT).as_posix(),'reason':'directory symlink/junction/reparse; not followed'})
            except OSError as e:
                dirs.remove(d);errors.append(str(e))
        for name in files:
            path=folder/name;rel=path.relative_to(ROOT).as_posix()
            try:
                s=path.lstat()
                linked=path.is_symlink() or bool(getattr(s,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
                category,purpose,keep,present,chapter,runtime=classify(rel)
                row={'path':rel,'bytes':s.st_size,'branch':rel.split('/')[0] if '/' in rel else '(gốc)',
                     'category':category,'purpose':purpose,'purpose_detail':'','retention':keep,'presentation':present,
                     'thesis_section':chapter,'runtime':runtime,'content_review':'Chỉ kiểm kê tên/loại/kích thước; không đọc nội dung nhị phân',
                     'entry_type':'link_not_followed' if linked else 'file','sha256_targeted':''}
                if not linked:
                    previous=previous_rows.get(rel)
                    if previous and int(previous['bytes'])==s.st_size and not rel.startswith('QUAN_LY_DU_AN/'):
                        row['purpose_detail']=previous.get('purpose_detail','')
                        if previous.get('content_review','').startswith('Đã đọc') or previous.get('reviewed')=='text_static':
                            row['content_review']='Đã đọc tĩnh toàn văn (tái dùng chỉ mục lượt trước; tên/kích thước đã quét lại)'
                        row['sha256_targeted']=previous.get('sha256_targeted','')
                        info=previous_index.get(rel)
                    else:
                        info=read_owned(path,row)
                    if info:source_index.append(info)
                    # Targeted duplicates: authored source/docs + delivered media; never hash huge environments/raw/model trees.
                    if category not in {'dependency','reference_code','git','cache_generated','runtime_binary','raw_data','derived_data_cache','model_or_matrix','result','result_support'} and path.suffix.lower() in CODE_SUFFIX | DOC_SUFFIX | {'.png','.svg','.json'}:
                        by_size[s.st_size].append(row)
                rows.append(row)
                if len(rows)%20000==0:
                    print(f'Đã kiểm kê {len(rows):,} tệp; đang ở {rel[:100]}',flush=True)
            except OSError as e:
                errors.append({'path':rel,'error':str(e)})
    hash_groups=defaultdict(list); target_hash_count=0
    for size,candidates in by_size.items():
        if len(candidates)<2 or size==0:continue
        for row in candidates:
            try:
                h=row['sha256_targeted'] or digest(ROOT/row['path']);row['sha256_targeted']=h;hash_groups[h].append(row['path']);target_hash_count+=1
            except OSError as e:errors.append({'path':row['path'],'error':str(e)})
    duplicates=[{'sha256':h,'paths':paths,'copies':len(paths),'bytes_each':(ROOT/paths[0]).stat().st_size} for h,paths in hash_groups.items() if len(paths)>1]
    branches=defaultdict(lambda:{'files':0,'bytes':0}); categories=defaultdict(lambda:{'files':0,'bytes':0}); folders=defaultdict(lambda:{'files':0,'bytes':0})
    for r in rows:
        for bucket,key in [(branches,r['branch']),(categories,r['category'])]:bucket[key]['files']+=1;bucket[key]['bytes']+=r['bytes']
        parts=r['path'].split('/')
        for n in range(1,min(len(parts),4)):
            k='/'.join(parts[:n]);folders[k]['files']+=1;folders[k]['bytes']+=r['bytes']
    own_generated={'DANH_MUC_TEP.csv','DANH_MUC_TEP_NGHIEN_CUU.csv','TU_DIEN_VAI_TRO.json','TONG_QUAN_KIEM_KE.json','CHI_MUC_NOI_DUNG.json','BAN_SAO_TRUNG_HASH.json','CHI_MUC_MA_VA_TAI_LIEU.md'}
    generated_rows=[r for r in rows if r['branch']=='QUAN_LY_DU_AN' and Path(r['path']).name in own_generated]
    summary={'snapshot_local_date':DATE,'snapshot_started_utc':started_utc,'snapshot_finished_utc':datetime.now(timezone.utc).isoformat(),'root':str(ROOT),'files':len(rows),'bytes':sum(r['bytes'] for r in rows),
             'inventory_generated_files_included':len(generated_rows),'inventory_generated_bytes_included':sum(r['bytes'] for r in generated_rows),
             'metadata_refresh_reuses_previous_text_index':args.refresh_metadata,
             'scope':'All local files including environment and .git metadata; reparse directories not followed; owned text read statically up to 5 MB each; original data/models not executed or deleted.',
             'branches':dict(sorted(branches.items())),'categories':dict(sorted(categories.items())),
             'large_folders':sorted([{'path':k,**v} for k,v in folders.items()],key=lambda r:r['bytes'],reverse=True)[:60],
             'top_files':sorted([{'path':r['path'],'bytes':r['bytes'],'category':r['category']} for r in rows],key=lambda r:r['bytes'],reverse=True)[:35],
             'owned_text_files_read':len(source_index),'python_sources_indexed':sum(Path(r['path']).suffix=='.py' for r in source_index),
             'syntax_review':[{'path':r['path'],'detail':r['syntax_detail']} for r in source_index if r.get('syntax')=='invalid_or_legacy'],
             'old_path_mentions':[{'path':r['path'],'count':r['old_path_mentions']} for r in source_index if r['old_path_mentions']],
             'targeted_hash_files':target_hash_count,'duplicate_groups':len(duplicates),'boundaries':boundaries,'errors':errors}
    columns=['path','bytes','branch','category','keep_code','presentation_code','purpose_detail','reviewed','entry_type','sha256_targeted']
    def compact(r):
        return {k:r[k] for k in ['path','bytes','branch','category','purpose_detail','entry_type','sha256_targeted']} | {
            'keep_code':keep_code(r['category']),'presentation_code':presentation_code(r['category']),
            'reviewed':'text_static' if r['content_review'].startswith('Đã đọc') else 'metadata_only'}
    with (DEST/'DANH_MUC_TEP.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(compact(r) for r in sorted(rows,key=lambda x:x['path'].lower()))
    with (DEST/'DANH_MUC_TEP_NGHIEN_CUU.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(compact(r) for r in rows if r['content_review'].startswith('Đã đọc') and (Path(r['path']).suffix.lower()=='.py' or len(r['path'].split('/'))<=2))
    role_dictionary={}
    for r in rows:
        role_dictionary.setdefault(r['category'],{k:r[k] for k in ['purpose','retention','presentation','runtime']})
    role_dictionary={'categories':role_dictionary,'branch_chapters':CHAPTERS,'keep_codes':{
        'GIU_NGUON_VA_BANG_CHUNG':'Giữ nguồn/kết quả/bằng chứng và phụ thuộc; không xóa chỉ vì không trình bày thân bài',
        'GIU_TOI_KHI_THAY_THE':'Có thể cài/dựng lại nhưng giữ tới khi có bản thay thế chạy được',
        'LUU_TRU':'Không là lõi hiện tại; lưu trữ để giải thích lịch sử và kết quả',
        'CO_THE_TAI_TAO':'Ứng viên dọn riêng sau xác minh; kiểm kê không xóa',
        'GIU_CHO_XEM_XET':'Chưa đủ căn cứ quyết định xóa'},'presentation_codes':{
        'KHONG_THAN_BAI':'Không cần đưa thân bài', 'PHU_LUC_CHON_LOC':'Phụ lục nếu liên quan',
        'MO_TA_KHONG_IN_TEP':'Mô tả phương pháp/nguồn/đầu ra; không in toàn bộ tệp',
        'CHON_LOC_THEO_KHUNG':'Chọn thông tin phù hợp chương/RQ, không chép mọi tệp'}}
    (DEST/'TU_DIEN_VAI_TRO.json').write_text(json.dumps(role_dictionary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for filename,value in [('TONG_QUAN_KIEM_KE.json',summary),('CHI_MUC_NOI_DUNG.json',source_index),('BAN_SAO_TRUNG_HASH.json',duplicates)]:
        (DEST/filename).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # A compact human table of every project Python source and first-level research document/configuration.
    lines=['# Chỉ mục mã và tài liệu nghiên cứu','',f'Kiểm kê ngày {DATE}. Đọc tĩnh nội dung để chỉ mục, không thực thi mã. CSV là danh mục đầy đủ mọi tệp; bảng này tập trung mã Python và tài liệu/cấu hình do dự án quản lý.','']
    selected=[r for r in rows if r['content_review'].startswith('Đã đọc') and (Path(r['path']).suffix.lower()=='.py' or len(r['path'].split('/'))<=2 and Path(r['path']).suffix.lower() in {'.md','.json','.toml','.lock','.ps1'})]
    current=None
    for r in sorted(selected,key=lambda x:(x['branch'].lower(),x['path'].lower())):
        if r['branch']!=current:
            current=r['branch'];lines += [f'## {current}','','| Tệp | Vai trò/tác dụng đọc từ nội dung | Sử dụng |','|---|---|---|']
        detail=(r['purpose_detail'] or r['purpose']).replace('|','/').replace('\n',' ')
        lines.append(f"| `{r['path']}` | {detail} | {r['presentation']} |")
    (DEST/'CHI_MUC_MA_VA_TAI_LIEU.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:summary[k] for k in ['files','bytes','owned_text_files_read','python_sources_indexed','targeted_hash_files','duplicate_groups','errors','boundaries']},ensure_ascii=False,indent=2))
    print(json.dumps({'branches':summary['branches'],'categories':summary['categories'],'top_files':summary['top_files'][:15]},ensure_ascii=False,indent=2))

if __name__=='__main__':main()

"""Export only full-cohort scores and retain the run provenance."""
import csv
import json
from pathlib import Path


def export_report(run_directory, destination):
    run = Path(run_directory).resolve()
    manifest = json.loads((run / 'run_manifest.json').read_text(encoding='utf-8-sig'))
    if manifest.get('status') != 'passed':
        raise ValueError('Lượt chạy chưa đạt; không xuất báo cáo thành công.')
    source = run / 'scores_initial.csv'
    with source.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError('Bảng điểm rỗng.')
    dest = Path(destination).resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    lines = ['# Kết quả toàn tập 493 clip', '',
             'Nguồn: `' + str(run) + '`. Điểm tính lại từ dự đoán đã lưu.',
             'Nhóm initial; không sử dụng cột tách ngày trong báo cáo này.', '',
             '| Cấu hình | V-measure | SD qua seed | Số seed |', '|---|---:|---:|---:|']
    for row in rows:
        lines.append(f"| `{row['method']}` | {float(row['full_v']):.5f} | {float(row['full_sd_across_seeds']):.5f} | {row['seed_count']} |")
    lines += ['', f"Số lượt fit benchmark mới trong nguồn: {manifest.get('new_benchmark_fits', 0)}.",
              'TSSC: `spectral_native`; TriG-LDA: `map_joint_spectral_r1`.',
              'SD bằng 0 trong nhóm seed này không bảo đảm độ ổn định trên dữ liệu khác.', '']
    # Refuse to overwrite any run input or an existing delivery artifact.
    with dest.open('x', encoding='utf-8') as stream:
        stream.write('\n'.join(lines))
    return dest

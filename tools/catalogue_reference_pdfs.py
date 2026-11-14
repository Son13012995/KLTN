"""Inventory reading copies and explicitly licensed Git distribution copies."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
LICENSES = {
    'duckworth2017': ('CC BY-NC-SA 2.5', 'https://etheses.whiterose.ac.uk/id/eprint/18850/', 'https://creativecommons.org/licenses/by-nc-sa/2.5/'),
    'vmeasure2007': ('CC BY-NC-SA 3.0', 'https://aclanthology.org/faq/copyright/', 'https://creativecommons.org/licenses/by-nc-sa/3.0/'),
    'chua2022': ('CC BY 4.0', 'https://www.mdpi.com/1424-8220/22/21/8458', 'https://creativecommons.org/licenses/by/4.0/'),
}


def main():
    sys.path.insert(0, 'C:/KLTN/.pdf-tools')
    import pymupdf
    catalogue = json.loads((ROOT/'references/catalogue.json').read_text(encoding='utf-8'))
    for key, source in {'ye2009':'references/notes/2026-09-18_part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf',
                        'rashidi2007':'references/notes/2026-09-18_part2/p_rashidi_120707.pdf'}.items():
        if (ROOT/source).exists() and not (ROOT/'references'/f'{key}.pdf').exists():
            shutil.copy2(ROOT/source, ROOT/'references'/f'{key}.pdf')
    cited = set(re.findall(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}', (ROOT/'report/latex/thesis.bbl').read_text(encoding='utf-8')))
    rows = []
    for key, item in catalogue.items():
        path = ROOT/'references'/f'{key}.pdf'
        row = dict(key=key, cited=key in cited, source=item['url'], citation=item['text'],
                   pdf_available=path.exists(), distribution='source_link_only')
        if path.exists():
            with pymupdf.open(path) as doc:
                if not len(doc) or doc.is_encrypted:
                    raise ValueError('Unreadable PDF: '+key)
                row.update(pages=len(doc), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                           bytes=path.stat().st_size, first_page_excerpt=doc[0].get_text()[:450], distribution='local_reading_copy')
        if key in LICENSES:
            license_name, evidence, url = LICENSES[key]
            row.update(license=license_name, license_evidence=evidence, license_url=url,
                       distribution='git_ready_with_attribution', modified=False)
        rows.append(row)
    (ROOT/'references/PDF_MANIFEST.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines = ['# Tài liệu tham khảo', '',
             f'Danh mục có {len(rows)} nguồn; {len(cited)} nguồn được trích trong báo cáo. PDF giữ nguyên nội dung và thông báo bản quyền. Giấy phép của mã dự án không áp dụng cho tài liệu bên thứ ba.',
             '', '## PDF có thể đưa vào Git', '',
             'Các bản sao sau phục vụ nghiên cứu và đánh giá phi thương mại, kèm thông tin ghi công và giấy phép:', '']
    for key, (license_name, evidence, url) in LICENSES.items():
        lines.append(f'- [{key}.pdf]({key}.pdf): {catalogue[key]["text"]} [{license_name}]({url}); [nguồn xác minh]({evidence}).')
    lines += ['', '## Danh mục đầy đủ', '', '| Khóa BibTeX | Có trích | PDF cục bộ | Cách cấp |', '|---|---|---|---|']
    for row in rows:
        lines.append(f'| [{row["key"]}]({row["source"]}) | {"Có" if row["cited"] else "Không"} | {"Có" if row["pdf_available"] else "Chưa có"} | {row["distribution"]} |')
    lines += ['', '`PDF_MANIFEST.json` ghi nguồn, hash, số trang và quyền chia sẻ từng tệp. Chạy `python tools/fetch_reference_pdfs.py` từ gốc repository để lấy bản đọc từ các URL đã ghi; xem `DOWNLOAD_REPORT.json` để biết tệp nào tải được.',
              '', 'Các bản đọc chưa có quyền tái phân phối rõ ràng được giữ cục bộ và không tự đưa lên Git. Người chấm có thể lấy chúng trực tiếp từ nguồn trong bảng. `leeds2016` là hồ sơ dữ liệu, không phải bài báo PDF. Tệp chưa tải được được ghi rõ, không thay bằng trang lỗi HTML hoặc một bài khác.',
              '', 'Có PDF trong repository không đồng nghĩa tất cả nguồn trích đã có bản PDF tại đó. Trạng thái từng nguồn trong manifest là căn cứ bàn giao.']
    (ROOT/'references/README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(sources=len(rows), cited=len(cited), local_pdfs=sum(row['pdf_available'] for row in rows), git_ready=len(LICENSES))))


if __name__=='__main__':
    main()

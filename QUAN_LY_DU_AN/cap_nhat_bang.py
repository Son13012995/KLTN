"""Refresh the compact inventory's active handoff/protocol files and render its summary table."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import csv
import json
import re
import kiem_ke_tep as inventory

ROOT=inventory.ROOT
DEST=inventory.DEST

def main():
    summary=json.loads((DEST/'TONG_QUAN_KIEM_KE.json').read_text(encoding='utf-8'))
    index={r['path']:r for r in json.loads((DEST/'CHI_MUC_NOI_DUNG.json').read_text(encoding='utf-8'))}
    with (DEST/'DANH_MUC_TEP.csv').open(encoding='utf-8-sig',newline='') as stream:
        reader=csv.DictReader(stream);columns=reader.fieldnames;rows={r['path']:r for r in reader}
    # These are the only locations being authored during this task; all research directories were fully scanned.
    paths=[p for p in ROOT.iterdir() if p.is_file()]
    for name in ['thesis_protocol','.vscode','QUAN_LY_DU_AN']:
        folder=ROOT/name
        if folder.exists():paths.extend(p for p in folder.rglob('*') if p.is_file() and not p.is_symlink())
    # Revisit the small residual group with the refined role rules. No need
    # to scan the 240k-file tree or load binary model artifacts again.
    paths.extend(ROOT/r['path'] for r in rows.values() if r['category']=='other_support')
    paths=list(dict.fromkeys(paths))
    refreshed=0
    for path in paths:
        rel=path.relative_to(ROOT).as_posix()
        cat,purpose,keep,present,chapter,runtime=inventory.classify(rel)
        original={'path':rel,'bytes':path.stat().st_size,'category':cat,'purpose_detail':'','content_review':'metadata_only'}
        info=inventory.read_owned(path,original)
        if info:index[rel]=info
        rows[rel]={'path':rel,'bytes':original['bytes'],'branch':rel.split('/')[0] if '/' in rel else '(gốc)',
                   'category':cat,'keep_code':inventory.keep_code(cat),'presentation_code':inventory.presentation_code(cat),
                   'purpose_detail':original['purpose_detail'],'reviewed':'text_static' if info else 'metadata_only',
                   'entry_type':'file','sha256_targeted':''}
        refreshed+=1
    for row in rows.values():
        row['category']=inventory.classify(row['path'])[0]
        row['keep_code']=inventory.keep_code(row['category'])
        row['presentation_code']=inventory.presentation_code(row['category'])
        row['reviewed']='text_static' if row['path'] in index else 'metadata_only'
        row['bytes']=int(row['bytes'])
    ordered=sorted(rows.values(),key=lambda x:x['path'].lower())
    with (DEST/'DANH_MUC_TEP.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(ordered)
    selected=[r for r in ordered if r['reviewed']=='text_static' and (Path(r['path']).suffix.lower()=='.py' or len(r['path'].split('/'))<=2)]
    with (DEST/'DANH_MUC_TEP_NGHIEN_CUU.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(selected)
    (DEST/'CHI_MUC_NOI_DUNG.json').write_text(json.dumps(list(index.values()),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    branches=defaultdict(lambda:{'files':0,'bytes':0});categories=defaultdict(lambda:{'files':0,'bytes':0})
    for row in ordered:
        for bucket,key in [(branches,row['branch']),(categories,row['category'])]:bucket[key]['files']+=1;bucket[key]['bytes']+=row['bytes']
    generated={'DANH_MUC_TEP.csv','DANH_MUC_TEP_NGHIEN_CUU.csv','TU_DIEN_VAI_TRO.json','TONG_QUAN_KIEM_KE.json','CHI_MUC_NOI_DUNG.json','BAN_SAO_TRUNG_HASH.json','CHI_MUC_MA_VA_TAI_LIEU.md'}
    own=[r for r in ordered if r['branch']=='QUAN_LY_DU_AN' and Path(r['path']).name in generated]
    summary.update(files=len(ordered),bytes=sum(r['bytes'] for r in ordered),branches=dict(sorted(branches.items())),categories=dict(sorted(categories.items())),
                   inventory_generated_files_included=len(own),inventory_generated_bytes_included=sum(r['bytes'] for r in own),
                   project_files_excluding_generated_inventory=len(ordered)-len(own),project_bytes_excluding_generated_inventory=sum(r['bytes'] for r in ordered)-sum(r['bytes'] for r in own),
                   owned_text_files_read=len(index),python_sources_indexed=sum(Path(p).suffix=='.py' for p in index),
                   active_handoff_protocol_files_reconciled=refreshed,active_reconciliation_finished_utc=datetime.now(timezone.utc).isoformat(),
                   source_index_python_list=[p for p in index if Path(p).suffix=='.py'])
    summary['old_path_mentions']=[{'path':p,'count':r['old_path_mentions']} for p,r in index.items() if r['old_path_mentions']]
    (DEST/'TONG_QUAN_KIEM_KE.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    dictionary=json.loads((DEST/'TU_DIEN_VAI_TRO.json').read_text(encoding='utf-8'))
    for row in ordered:
        cat,purpose,keep,present,chapter,runtime=inventory.classify(row['path'])
        dictionary['categories'][cat]={'purpose':purpose,'retention':keep,'presentation':present,'runtime':runtime}
    dictionary['branch_chapters']=inventory.CHAPTERS
    (DEST/'TU_DIEN_VAI_TRO.json').write_text(json.dumps(dictionary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# Chỉ mục mã và tài liệu nghiên cứu','',f'Ngày {inventory.DATE}. Mỗi hàng lấy từ đọc tĩnh nội dung thực. Đây không phải kiểm toán từng dòng hoặc tuyên bố đã thực thi mọi file. Danh mục tệp đầy đủ trong DANH_MUC_TEP.csv.','']
    current=None
    for row in selected:
        if row['branch']!=current:
            current=row['branch'];lines += [f'## {current}','','| Tệp | Tác dụng đọc từ nội dung | Trình bày |','|---|---|---|']
        purpose=(row['purpose_detail'] or inventory.classify(row['path'])[1]).replace('|','/')
        lines.append(f"| `{row['path']}` | {purpose} | {row['presentation_code']} |")
    (DEST/'CHI_MUC_MA_VA_TAI_LIEU.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    total=summary['project_bytes_excluding_generated_inventory']
    stats=[f"Ảnh chụp metadata hoàn tất UTC: `{summary.get('snapshot_finished_utc','lượt quét đầu')}`; đối chiếu lại nhóm protocol/hồ sơ đang biên tập tới `{summary['active_reconciliation_finished_utc']}`.",'',
           f"Đã kiểm kê **{summary['project_files_excluding_generated_inventory']:,} tệp / {total/2**30:.2f} GiB**, không tính bảy bảng kiểm kê tự sinh. CSV đầy đủ còn liệt kê các bảng tự sinh như tệp quản lý.",'',
           f"Đọc tĩnh/chỉ mục **{summary['owned_text_files_read']:,} tệp văn bản**, trong đó **{summary['python_sources_indexed']} mã Python**. Lượt refresh chỉ quét lại metadata và bổ sung/cập nhật nhóm tệp mới; chỉ mục nội dung trước đó được dùng lại. Có **{len(summary['errors'])} lỗi truy cập** được ghi và **{len(summary['boundaries'])} ranh giới reparse không theo**.",'',
           '| Nhóm lớn | Số tệp | Dung lượng GiB |','|---|---:|---:|']
    for cat in ['model_or_matrix','raw_data','dependency','git','result','derived_data_cache','cache_generated']:
        value=categories.get(cat,{'files':0,'bytes':0});stats.append(f"| `{cat}` | {value['files']:,} | {value['bytes']/2**30:.3f} |")
    stats+=['',f"Phép tìm bản sao có mục tiêu: {summary['targeted_hash_files']} tệp đã được hash, {summary['duplicate_groups']} nhóm trùng. Không quét hash mọi mô hình hoặc raw data. Junction `v7_pre2018_validation/node_modules` không được theo; không đưa nội dung đích ngoài cây vào số lượng."]
    note=DEST/'PHAN_LOAI_TEP.md';content=note.read_text(encoding='utf-8')
    content=re.sub(r'<!-- STATS_START -->.*?<!-- STATS_END -->','<!-- STATS_START -->\n'+'\n'.join(stats)+'\n<!-- STATS_END -->',content,flags=re.S)
    note.write_text(content,encoding='utf-8')
    print(json.dumps({k:summary[k] for k in ['project_files_excluding_generated_inventory','project_bytes_excluding_generated_inventory','owned_text_files_read','python_sources_indexed','active_handoff_protocol_files_reconciled']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()

# LP-Mine: Code va trang thai kiem chung

Project standalone cho paper **Yang Ye, Yu Zheng, Yukun Chen, Jianhua Feng, Xing Xie (MDM 2009)**, *Mining Individual Life Pattern Based on Location History*.

**Chua hoan thanh tai lap Hinh 8.** GeoLife 1.3 la ban du lieu cong khai cua cung du an; chua co bang chung no chua dung cohort/snapshot cua thi nghiem 2009. Ket qua chi dung ma dia diem khong du de doi chieu voi thi nghiem co chu giai thoi gian.

Xem [RESULTS.md](RESULTS.md) de doc ket luan hien tai va [REPRODUCTION_AUDIT.md](REPRODUCTION_AUDIT.md) de xem dieu kien con thieu.

## Cac nhanh code

| File | Chuc nang | Gioi han |
|---|---|---|
| `run_experiment.py` | Thi nghiem chuoi ky hieu tren cache legacy, loc CV | Khong giu arrival/duration; khong tai lap Hinh 8 |
| `audit_selection.py` | So CV voi top-support cung ngan sach, bootstrap theo user, do phu ngay | Kiem tra lai thi nghiem da xem; khong phai test moi |
| `run_temporal_reference.py` | GPS -> stay point -> OPTICS -> chuoi co arrival/duration -> closed patterns -> minimum rectangle | MILP giai muc tieu V.C; chua tai lap coreset/cau hinh tac gia |
| `run_coreset_sensitivity.py` | Liet ke subset toi da 2 diem, noi rectangle va so voi exact reference | Phep thu do nhay co khai bao truoc; khong phuc hoi epsilon/subset size goc |

Miner mac dinh khai pha moi do dai thuong xuyen. `--max-pattern-length 4` chi la che do legacy; loc closed tren mot tap bi cat do dai khong dam bao closed trong toan bo co so du lieu.

## Cai dat va chay

Python 3.12 tren Windows, PowerShell:

```powershell
cd D:\KLTN\research/2026-09-18_lp-mine-reproduction
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe prepare_data.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`prepare_data.py` tai tu Microsoft, kiem tra SHA256 archive va inventory file da giai nen. Cache thoi gian moi con luu SHA256 tung file trajectory; viec file goc thay doi lam thay cache key. Khong can thu muc references/notes/2026-09-18_part1/references/notes/2026-09-18_part2 de chay code.

Chay kiem tra nho tren ba user:

```powershell
.\run_all.ps1 -Smoke
```

Chay nhanh tham chieu thoi gian tren tat ca user cong khai du dieu kien:

```powershell
.\run_all.ps1
```

Chay truc tiep voi cohort tuy chon:

```powershell
.\.venv\Scripts\python.exe run_temporal_reference.py --users 010,051,052 --thresholds 0.1,0.2 --output-dir outputs_temporal_smoke
```

Chay lai phep kiem tra loc pattern voi cac ket qua legacy hien co:

```powershell
.\.venv\Scripts\python.exe audit_selection.py
```

Kiem tra doc lap support va metric cua luot temporal 41 user:

```powershell
.\.venv\Scripts\python.exe verify_reference.py
```

Verifier dung greedy matching co rang buoc bounds, doc lap voi cach liet ke embeddings
cua experiment, va kiem tra hash code/cac file ket qua.

Chay phep thu coreset tren cohort tham chieu da luu va kiem tra doc lap:

```powershell
.\.venv\Scripts\python.exe run_coreset_sensitivity.py
.\.venv\Scripts\python.exe verify_coreset_sensitivity.py
```

Nhanh nay can luot temporal reference da hoan thanh va co `verification.json`.
Mac dinh doc `outputs_temporal_legacy_cohort`; dung `--reference-dir` de chi dinh
mot luot khac. Protocol nam trong `CORESET_PROTOCOL.md`. Ca hai lenh co duong dan
mac dinh tinh tu file script, khong phu thuoc CWD.

Chay nhanh ky hieu sang thu muc ket qua moi:

```powershell
.\run_all.ps1 -Mode Symbolic
```

Runner dung ngay khi mot lenh Python tra exit code khac 0. Cac file output duoc sinh lai trong thu muc cua tung lenh. Neu chi chay smoke, ket qua khong dai dien cho toan bo du lieu.

## Quy uoc temporal reference

- Threshold: distance 200 m, duration >30 phut; NoP=4, radius 150 m.
- Detector bam pseudocode Hinh 3: trung binh bao gom ca diem dau tien vuot 200 m, leaving la timestamp cua diem do.
- Lich su user lien tuc; ghi ro gap >24 gio va stay >24 gio. Khong mac dinh coi gap khong quan sat la dung yen that.
- GeoLife 1.3 luu GMT. `--utc-offset-hours 8` la gia dinh gio Bac Kinh; co the doi, chua biet clock paper goc. Du lieu ngoai Trung Quoc khong duoc tu dong doi theo local timezone.
- Giu ngay co GPS nhung khong co place duoc cluster nhu chuoi rong. Ngay khong co GPS khong vao mau so; chinh sach paper khong duoc cong bo ro.
- Mac dinh split theo chan/le so ngay lich tinh tu ngay dau co GPS. `--split observed_index` dung thu tu ngay quan sat; hai cach khac nhau khi co ngay bi thieu.
- Giu lai moi visit, ke ca place lap lien tiep; giu moi embedding khi khop thoi gian.
- Support dem ngay, khong dem occurrence. Moi vector co arrival va duration theo phut cho tung vi tri cua mau.
- Muc tieu rectangle la **tong do dai canh**, theo V.C, khong phai tich the tich.
- Solver gioi han thoi gian; luu trang thai certified/uncertified. Tong hop certified chi bao gom user ma moi pattern duoc chung nhan toi uu, va luon luu so user/pattern bi loai.
- Rectangle hai chieu duoc giai chinh xac bang boundary scan, tranh big-M tren duration rat lon; cac chieu cao hon dung MILP/HiGHS. Ca hai cung giai muc tieu V.C, khong thay the duoc bang chung ve coreset goc.
- OPTICS fit tren ca slice theo pipeline paper, nen day la preprocessing transductive. Khong dien giai split odd/even thanh mo hinh forecast online.

## File ket qua

`outputs_selection_audit`: `summary.csv`, `per_user.csv`, `audit.json`, `lineage.json`.

`outputs_temporal_legacy_cohort`: luot tham chieu tren danh sach 41 user cua thi nghiem legacy. `models.json` luu bounds arrival/duration, support train/test, objective va chung nhan solver. `users.json` luu ngay train/test va chat luong quan sat.

`outputs_coreset_sensitivity`: subset, bounds, counts, candidate budget, loi rieng
tung model, cohort chung, paired bootstrap va hash provenance. 12/39 user bi
loai khoi so sanh chung vi it nhat mot bien the khong co nghiem. Khong lay diem
tren 27 user so truc tiep voi exact reference tren 39 user.

`outputs_development`, `outputs_confirmation`: so lieu legacy ngay 05/10/2026, duoc giu vi audit_selection.py can chung de kiem tra doi chung cung ngan sach. Bao cao ket luan cu da duoc xoa khi don du an. Ket luan hien hanh chi nam o RESULTS.md.

## Nguon

- [Paper goc do Microsoft luu](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf)
- [GeoLife Download Center](https://www.microsoft.com/en-us/download/details.aspx?id=52367)
- `raw/Geolife Trajectories 1.3/User Guide-1.3.pdf`, muc 4.1 va release history.

## Kiem tra doc lap da thuc hien

Ngay 06/10/2026: tao mot venv Python 3.12 sach, cai 7 package trong requirements.lock,
chay tests va temporal smoke tu CWD D:\KLTN bang duong dan tuyet doi. 14 tests pass;
khong dung package o references/notes/2026-09-18_part1/references/notes/2026-09-18_part2 hay system-site-packages. Helper PowerShell cung
duoc kiem tra dung ngay khi Python tra exit code 7.

Luot temporal 41 user co 414 boxes o 8 nguong; independent verifier da doi chieu
toan bo support train/test, 188 per-user rows va cac weighted aggregate. Bao cao
nay chi xac nhan computational reference, khong xac nhan tai lap paper goc.

Them 6 tests cho expanded-candidate search: tong 20 tests pass trong venv sach.
Phep thu support 0.1 co 909 boxes kha thi, 75 loi da ghi ro; verifier khong goi
search module, doi chieu support, cohort chung, weighted metrics va paired CI.



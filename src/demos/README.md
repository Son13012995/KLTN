# Code minh họa để giải thích tài liệu

Các ví dụ ở đây giúp kiểm tra cách hiểu phép tính. Bằng chứng thực nghiệm thật nằm trong [Duckworth](../research/2026-09-07_duckworth-reproduction/README.md) và [LP-Mine](../research/2026-09-18_lp-mine-reproduction/README.md).

| File | Giá trị khi báo cáo | Phạm vi |
|---|---|---|
| `duckworth/demo_thesis.py` | QDC/QTC, khoảng Allen, graph paths, histogram, LSA/LDA và V-measure | Ví dụ nhỏ và ma trận trong nguồn, không phải B1 Leeds |
| `duckworth/test_demo.py` | Kiểm tra các phép tính minh họa | Không xác nhận hiệu năng benchmark |
| `pattern_concepts.py` | Support đếm theo ngày của LP-Mine và dung sai chu kỳ trong Rashidi | Chưa cài FPAM/HAM/AAM đầy đủ |

Chạy tại thư mục gốc `D:\KLTN`:

```powershell
.\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe .\src/demos\duckworth\demo_thesis.py --section all
.\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe .\src/demos\duckworth\test_demo.py
.\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe .\src/demos\pattern_concepts.py
```

Kết quả sinh vào thư mục `outputs` cạnh từng demo. Ví dụ chu kỳ giữ nguyên mốc `[8; 32,1; 55,9; 80]` giờ của ví dụ cũ, cho khoảng `[24,1; 23,8; 24,1]` giờ. Việc này không biến ví dụ thành một lần chạy FPAM. Các ví dụ MG-PrefixSpan/GMM ngoài phạm vi đã được loại khỏi bộ trình bày.

"""Điểm chạy duy nhất cho các thực nghiệm trong khóa luận.

Mở tệp này và bấm Run Python File trong VS Code. Mặc định chỉ đối chiếu kết quả
đã lưu, KHÔNG huấn luyện lại. Học mới dùng --fresh hoặc cấu hình Run and Debug;
đổi RUN_SECTION bên dưới hoặc xem PROTOCOL_THUC_NGHIEM.md để chọn phần khác.
"""
from pathlib import Path
import os
import subprocess
import sys

sys.dont_write_bytecode = True

# Chọn: quick, all, scores, topic, ablation, days, failure, segments, nested,
# convergence, query, tests, integrity. Cả quick và all đều KHÔNG huấn luyện lại.
# Học mới cần tham số --fresh hoặc cấu hình Run and Debug có tên "học mới".
RUN_SECTION = "quick"
ROOT = Path(__file__).resolve().parent


def main():
    expected = ROOT / ".venv-thesis" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if expected.is_file() and Path(sys.executable).resolve() != expected.resolve():
        return subprocess.call([str(expected), "-X", "utf8", "-B", str(Path(__file__).resolve()), *sys.argv[1:]])
    os.environ.setdefault("PYTHONUTF8", "1")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    from thesis_protocol.runner import run
    return run(ROOT, RUN_SECTION)


if __name__ == "__main__":
    raise SystemExit(main())

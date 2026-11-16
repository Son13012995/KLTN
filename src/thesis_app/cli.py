"""Explicit modes prevent replay being presented as training."""
import argparse
import sys
from .pipeline import run_protocol
from .reporting import export_report


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='Demo KLTN TSSC trên đặc trưng đã chuẩn bị.')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('check', help='Kiểm tra môi trường/hash; không học mới')
    sub.add_parser('scores', help='Replay điểm từ dự đoán đã lưu; không học mới')
    sub.add_parser('tests', help='Chạy 9 kiểm thử lõi')
    query = sub.add_parser('query', help='Suy luận bằng mô hình đã học; không fit lại')
    query.add_argument('--day', default='2016-04-08', choices=['2016-04-05', '2016-04-06', '2016-04-07', '2016-04-08', '2016-04-11'])
    fresh = sub.add_parser('train', help='Fit mới trên toàn tập; không trích lại dữ liệu thô')
    fresh.add_argument('--model', choices=['tssc', 'gibbs-lda', 'pam', 'tssc-controls', 'trig-lda'], required=True)
    fresh.add_argument('--seed', type=int, default=501)
    report = sub.add_parser('report', help='Xuất bảng toàn tập từ một lượt scores đạt')
    report.add_argument('--run', required=True)
    report.add_argument('--output', required=True)
    args = parser.parse_args(argv)
    if args.command == 'report':
        try:
            print(export_report(args.run, args.output))
            return 0
        except (OSError, ValueError, KeyError) as exc:
            parser.exit(1, f'Không xuất được báo cáo: {exc}\n')
    if args.command == 'train':
        if args.seed < 0 or args.seed >= 2**32:
            parser.error('Seed phải nằm trong [0, 2**32).')
        arguments = ['--fresh', '--split', 'full', '--seeds', str(args.seed)]
        families = {'tssc': 'tssc', 'gibbs-lda': 'gibbs', 'pam': 'pam', 'tssc-controls': 'controls'}
        arguments += ['--family', families[args.model]] if args.model in families else ['--profiles', 'map_joint_spectral_r1']
        print('HUẤN LUYỆN MỚI trên đặc trưng đã chuẩn bị.', flush=True)
    else:
        arguments = ['--check'] if args.command == 'check' else ['--section', args.command]
        if args.command == 'query':
            arguments += ['--query-day', args.day]
        print('KIỂM TRA/REPLAY; không huấn luyện benchmark mới.', flush=True)
    return run_protocol(arguments)

"""Resolve relocated files while preserving original experiment manifests on disk.

Historical registrations describe pre-refactor paths and source hashes. Their
in-memory view is adapted using the explicit, reviewable source-change ledger.
Current bytes still have to match the recorded post-refactor hashes.
"""
from functools import lru_cache
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def layout():
    return json.loads((ROOT / 'docs/LAYOUT.json').read_text(encoding='utf-8'))


def relocate(value):
    """Translate a relative path or legacy absolute path, preserving separators."""
    if not isinstance(value, str):
        return value
    for item in layout()['directories']:
        old, new = item['old'], item['new']
        pattern = r'(?<![\w-])' + re.escape(old) + r'(?=$|[/\\])'
        value = re.sub(pattern, lambda m: new.replace('/', '\\') if '\\' in value else new, value)
    return value


@lru_cache(maxsize=1)
def changed_hashes():
    ledger = json.loads((ROOT / 'docs/REFACTOR_SOURCE_CHANGES.json').read_text(encoding='utf-8'))
    return {item['before_sha256']: item['after_sha256'] for item in ledger['changes']}


def historical_view(value):
    if isinstance(value, dict):
        return {relocate(key): historical_view(item) for key, item in value.items()}
    if isinstance(value, list):
        return [historical_view(item) for item in value]
    if isinstance(value, str):
        return changed_hashes().get(value, relocate(value))
    return value


class HistoricalJSON:
    @staticmethod
    def loads(*args, **kwargs):
        return historical_view(json.loads(*args, **kwargs))

    @staticmethod
    def load(*args, **kwargs):
        return historical_view(json.load(*args, **kwargs))


historical_json = HistoricalJSON()

"""Paper_Scholar의 saved_papers.db를 읽기 전용으로 조회한다."""
import sqlite3
from contextlib import closing

from django.conf import settings

DB_PATH = settings.PAPER_SCHOLAR_ROOT / 'data' / 'paper_list' / 'saved_papers.db'


def _connect():
    # mode=ro: 팀 원본 데이터를 실수로라도 수정하지 않도록 읽기 전용으로 연다.
    conn = sqlite3.connect(f'file:{DB_PATH.as_posix()}?mode=ro', uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def list_papers(keyword=''):
    sql = 'SELECT id, title, authors FROM papers'
    params = []
    if keyword:
        sql += ' WHERE title LIKE ?'
        params.append(f'%{keyword}%')
    sql += ' ORDER BY title'
    with closing(_connect()) as conn:
        return [dict(row) for row in conn.execute(sql, params)]


def get_paper(paper_id):
    with closing(_connect()) as conn:
        row = conn.execute(
            'SELECT id, title, authors, summary, pdf_url FROM papers WHERE id = ?',
            [paper_id],
        ).fetchone()
    return dict(row) if row else None

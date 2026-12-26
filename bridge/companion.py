"""Opt-in, project-scoped T3 companion. All changes go through the installed t3 CLI."""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from contextlib import closing
import sqlite3
import subprocess
import tempfile

if __package__:
    from .t3_pebble import DB
else:
    from t3_pebble import DB


class Unavailable(Exception):
    pass


def cli(*args, message=None):
    # Never put the user's text in the process list or invoke a shell.
    try:
        proc = subprocess.run(['t3', 'thread', *args, '--json'], input=message or '',
                              capture_output=True, text=True, timeout=10, check=True)
        return json.loads(proc.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as err:
        if message is not None:
            raise Unavailable('发送结果未知，请先在 T3 核对，勿重复发送。') from err
        raise Unavailable('无法读取 T3，请检查命令行和项目。') from err


def clean(text):
    text = re.sub(r'```.*?(?:```|$)', '〔代码略〕', text or '', flags=re.S)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return ' '.join(text.replace('**', '').replace('`', '').split())


@dataclass(frozen=True)
class Card:
    thread: str
    run: str
    title: str
    phase: str
    goal: str = ''
    update: str = ''
    request: str = ''
    question: str = ''
    options: tuple = ()


def pending(db, thread):
    """Only an individual, unresolved user question. Never an approval."""
    con = sqlite3.connect(Path(db).expanduser().resolve().as_uri()+'?mode=ro', uri=True, timeout=.5)
    try:
        con.execute('PRAGMA query_only=ON')
        con.execute('BEGIN')
        raw = con.execute("""
          SELECT q.runtime_request_id,i.payload_json
          FROM orchestration_v2_projection_runtime_requests q
          LEFT JOIN orchestration_v2_projection_turn_items i
            ON i.thread_id=q.thread_id AND i.type='user_input_request'
           AND json_extract(i.payload_json,'$.requestId')=q.runtime_request_id
          WHERE q.thread_id=? AND q.status='pending' AND q.resolved_at IS NULL
          LIMIT 2""", (thread,)).fetchall()
        kinds = con.execute("""SELECT kind FROM orchestration_v2_projection_runtime_requests
            WHERE thread_id=? AND status='pending' AND resolved_at IS NULL""", (thread,)).fetchall()
        if len(raw) != 1 or not raw[0][1] or kinds != [('user_input',)]:
            return None
        key, payload = raw[0]
        questions = json.loads(payload)['questions']
        if len(questions) != 1:
            return None
        question = questions[0]
        options = tuple(o['label'] for o in question.get('options') or [])
        if not question.get('question') or any(not isinstance(o,str) or not o for o in options):
            return None
        return key, question['question'], options
    except (ValueError, TypeError, KeyError, AttributeError, IndexError):
        return None
    finally:
        con.close()


def phase_for(row):
    if row.get('waitingForInput') or row.get('pendingRequestCount'):
        return '待处理'
    if row['status'] in ('completed', 'complete', 'success', 'succeeded'):
        return '已完成'
    if row['status'] in ('failed', 'interrupted', 'cancelled', 'canceled', 'error', 'stopped'):
        return '已中断'
    if row.get('activeRunId') or row['status'] in ('running', 'waiting', 'starting', 'preparing', 'queued'):
        return '工作中'
    return '最近'


class Project:
    def __init__(self, folder, write=False, db=DB):
        self.path = str(Path(folder).expanduser().resolve(strict=True))
        self.db = db
        self.write = write

    def cards(self):
        rows = cli('list', '--project', self.path)
        result = []
        # Asynchronous questions can stay open while a run is still working.
        open_threads = set()
        try:
            with closing(sqlite3.connect(Path(self.db).expanduser().resolve().as_uri()+'?mode=ro',
                                         uri=True, timeout=.5)) as con:
                con.execute('PRAGMA query_only=ON')
                open_threads = {r[0] for r in con.execute(
                    "SELECT DISTINCT thread_id FROM orchestration_v2_projection_runtime_requests "
                    "WHERE status='pending' AND resolved_at IS NULL")}
        except sqlite3.Error:
            pass
        for row in rows:
            if row.get('settled') or row.get('archived'):
                continue
            card = Card(row['threadId'], row.get('latestRunId'), row['title'], phase_for(row))
            if card.phase == '待处理' or card.thread in open_threads:
                card = Card(card.thread, card.run, card.title, '待处理')
                try:
                    question = pending(self.db, card.thread)
                except sqlite3.Error:
                    question = None
                if question:
                    card = Card(card.thread, card.run, card.title, '等你回答', '', '', *question)
            result.append(card)
        order = ['等你回答','待处理','工作中','已完成','已中断','最近']
        return sorted(result, key=lambda c: order.index(c.phase))

    def detail(self, card):
        data = cli('show', card.thread, '--messages', '24')
        row = data['thread']
        if row['threadId'] != card.thread or row.get('latestRunId') != card.run:
            raise Unavailable('任务已更新，请重新打开。')
        messages = [m for m in data['messages'] if m.get('runId') == card.run and m.get('text')]
        goal = next((clean(m['text']) for m in messages if m['role']=='user'), '')
        update = next((clean(m['text']) for m in reversed(messages) if m['role']=='assistant'), '')
        return Card(card.thread, card.run, card.title, card.phase, goal[:240], update[:720],
                    card.request, card.question, card.options)

    def submit(self, draft, card=None):
        if not self.write:
            raise Unavailable('当前是只读模式。')
        draft = draft.strip()
        if not draft or len(draft)>500 or '\x00' in draft:
            raise Unavailable('请输入 1 到 500 个字符。')
        if card is None:
            result = cli('start', self.path, '-', message=draft)
            if isinstance(result, dict) and (result.get('threadId') or (result.get('thread') or {}).get('threadId')):
                return 'T3 已返回新会话。请在列表查看进展。'
            raise Unavailable('结果未知，请刷新列表核对，勿重复发送。')
        if not card.request:
            raise Unavailable('只能回答等待中的单个问题。')
        # A stale screen must not turn an old answer into a new turn.
        current = next((c for c in self.cards() if c.thread == card.thread), None)
        if not current or (current.run,current.request,current.question,current.options) != (
                card.run,card.request,card.question,card.options):
            raise Unavailable('问题已更新或失效，没有发送。')
        result = cli('send', card.thread, '-', message=draft)
        if isinstance(result, dict) and result.get('error'):
            raise Unavailable('T3 未确认接收，请回电脑核对。')
        # The CLI targets a thread, so don't claim atomic request-level delivery.
        with closing(sqlite3.connect(Path(self.db).expanduser().resolve().as_uri()+'?mode=ro',
                                     uri=True, timeout=.5)) as con:
            state = con.execute('SELECT status FROM orchestration_v2_projection_runtime_requests '
                                'WHERE thread_id=? AND runtime_request_id=?',
                                (card.thread,card.request)).fetchone()
        if state == ('resolved',):
            return '命令已提交，原问题已标记为已解决。'
        return '命令已提交，结果仍待核对。请勿重复提交。'


def ssh(host, command):
    if not re.fullmatch(r'[a-zA-Z0-9_][\w.@-]*', host):
        raise Unavailable('请使用 SSH 主机别名或 user@host。')
    return ['ssh','-T','-oBatchMode=yes','-oStrictHostKeyChecking=yes','-oConnectTimeout=6',
            '-oServerAliveInterval=5','-oServerAliveCountMax=2','-oForwardAgent=no',
            '-oClearAllForwardings=yes',host,command]


def dictate(host, model, language='zh'):
    """Explicit 8-second recording on the board. Transcribe locally into an unsent draft."""
    with tempfile.TemporaryDirectory() as folder:
        wave = Path(folder)/'idea.wav'
        with wave.open('wb') as out:
            subprocess.run(ssh(host, 'arecord -q -t wav -f S16_LE -r 16000 -c 1 -d 8'),
                           stdout=out, check=True, timeout=18)
        if not 1024 < wave.stat().st_size < 300000:
            raise Unavailable('未录到有效音频。')
        proc = subprocess.run(['whisper-cli','-m',str(model),'-l',language,'-nt','-f',str(wave)],
                              capture_output=True, check=True, text=True, timeout=60)
        return proc.stdout.strip()

#!/usr/bin/env python3
"""Read-only T3 Code v0.1.17 status bridge. No message, title or answer access."""
import argparse
import ipaddress
import os
from pathlib import Path
import secrets
import shutil
import socket
import sqlite3
import subprocess
import sys
import time

DB = Path(os.getenv('T3CODE_HOME', str(Path.home()/'.t3')))/'userdata/statev2.sqlite'
PORT = 38510
ACTIVE = """
SELECT DISTINCT t.thread_id FROM orchestration_v2_projection_threads t
JOIN orchestration_v2_projection_runs r ON t.thread_id=r.thread_id
WHERE t.deleted_at IS NULL AND t.archived_at IS NULL AND r.completed_at IS NULL
AND r.status IN ('preparing','queued','starting','running','waiting')
ORDER BY t.thread_id
"""
ASK = """
SELECT q.thread_id,q.runtime_request_id FROM orchestration_v2_projection_runtime_requests q
JOIN orchestration_v2_projection_threads t ON q.thread_id=t.thread_id
WHERE q.kind='user_input' AND q.status='pending' AND q.resolved_at IS NULL
AND t.archived_at IS NULL AND t.deleted_at IS NULL ORDER BY q.thread_id
"""

def read(db):
    """One consistent SQLite snapshot, including the WAL. Never open as immutable."""
    con = sqlite3.connect(db.expanduser().resolve().as_uri()+'?mode=ro', uri=True, timeout=.5)
    try:
        con.execute('PRAGMA query_only=ON')
        con.execute('BEGIN')
        return {r[0] for r in con.execute(ACTIVE)}, set(con.execute(ASK))
    finally:
        con.close()

class Summary:
    """Anonymous local session numbers. Only a new request advances the audible alert."""
    def __init__(self):
        self.labels = {}
        self.prev = set()
        self.nonce = secrets.randbits(31) or 1
        self.next_label = 1

    def update(self, active, questions):
        waiting = {thread for thread, _ in questions}
        working = active - waiting
        fresh = bool(questions-self.prev)
        self.prev = questions.copy()
        if fresh:
            self.nonce = self.nonce % 0xffffffff + 1
        priority = sorted(waiting) + sorted(working)
        visible = set(priority[:32])
        self.labels = {k:v for k,v in self.labels.items() if k in visible}
        for key in priority[:32]:
            if key in self.labels:
                continue
            while self.next_label in self.labels.values():
                self.next_label = self.next_label%99+1
            self.labels[key] = self.next_label
            self.next_label = self.next_label%99+1
        rows = sorted(self.labels[t] for t in visible & waiting)
        rows = [r|128 for r in rows] + sorted(self.labels[t] for t in visible & working)
        head = b'T3P1'+bytes([min(255,len(working)), min(255,len(waiting))])
        return head+self.nonce.to_bytes(4,'big')+bytes(rows).ljust(32,b'\0'),fresh

def main():
    if __package__:
        from .language import prefer_english
    else:
        from language import prefer_english
    english = prefer_english()

    def local(zh, en):
        return en if english else zh

    p=argparse.ArgumentParser(description=local('T3 Code → T3 Pebble，仅读工作状态和待答标记', 'T3 Code → T3 Pebble · Read-only task and question counts'))
    p.add_argument('--db',type=Path,default=DB)
    p.add_argument('--board',type=ipaddress.IPv4Address,help=local('板子在可信局域网中的 IPv4', 'Board IPv4 address on a trusted LAN'))
    p.add_argument('--pipe',action='store_true',help=local('将二进制摘要交给本机窗口', 'Pipe binary status packets to the local window'))
    p.add_argument('--once',action='store_true',help=local('读取一次后退出', 'Read once and exit'))
    p.add_argument('--sound',action='store_true',help=local('新提问时让 Mac 播放一次提示音', 'Play a Mac chime for each new question'))
    p.add_argument('--demo',action='store_true',help=local('仅发模拟状态，不读取 T3', 'Send simulated data without accessing T3'))
    args=p.parse_args()
    if args.board and (not args.board.is_private or args.board.is_multicast or args.board.is_unspecified):
        p.error(local('仅支持内网或回环 IPv4', 'Use a private or loopback IPv4 address'))
    snd=shutil.which('afplay') if args.sound else None
    if args.sound and not snd:p.error(local('找不到 afplay', 'afplay not found'))
    root=Path(__file__).resolve().parents[1]
    tone=root/'output/bin/notify.wav'
    if not tone.is_file():tone=root/'docs/notify.wav'
    if snd and not tone.is_file():p.error(local('缺少提示音，请先执行 make output/bin/notify.wav', 'Missing tone. Run make output/bin/notify.wav first.'))
    state=Summary()
    start=time.monotonic()
    previous=None
    sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    while True:
        try:
            if args.demo:
                elapsed=int(time.monotonic()-start)%24
                sample=({'a','b','c'},{('b','q')} if 5<=elapsed<17 else set())
            else:
                sample=read(args.db)
            packet,fresh=state.update(*sample)
            if args.board:sock.sendto(packet,(str(args.board),PORT))
            if args.pipe:
                sys.stdout.buffer.write(packet)
                sys.stdout.buffer.flush()
            elif packet!=previous:
                source = local('模拟', 'Demo') if args.demo else 'T3'
                print(source, local(f'· 工作中 {packet[4]} · 等你回答 {packet[5]}',
                                    f'· Working {packet[4]} · Waiting {packet[5]}'), flush=True)
            previous=packet
            if fresh and snd:
                subprocess.Popen([snd,'-v','0.25',str(tone)],stderr=subprocess.DEVNULL)
            if args.once:return 0
        except BrokenPipeError:
            return 0
        except (sqlite3.Error,OSError) as err:
            if previous is not False:print(local('状态源不可用，暂停发送。', 'Status unavailable. Transmission paused.'),err,file=sys.stderr)
            previous=False
            if args.once:return 1
        time.sleep(2)

if __name__=='__main__':
    try: sys.exit(main())
    except KeyboardInterrupt: pass

"""480×800 interactive companion, with either a local Tk window or an SSH display."""
import argparse
from functools import lru_cache
import os
from pathlib import Path
import select
import sqlite3
import struct
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont
if __package__:
    from .companion import Project, Unavailable, dictate, ssh
else:
    from companion import Project, Unavailable, dictate, ssh

BG, FG, SUB, TILE, HOT = '#103633', '#fff8e7', '#b6d7c7', '#214c46', '#ffad76'
FONT = os.getenv('PEBBLE_FONT', '/System/Library/Fonts/Hiragino Sans GB.ttc')
ROOT = Path(__file__).resolve().parents[1]
ERRORS = (Unavailable, sqlite3.Error, OSError, subprocess.SubprocessError, KeyError, ValueError, TypeError)


@lru_cache(maxsize=10)
def font(size):
    return ImageFont.truetype(FONT, size)


def wrap(text, size, width=396):
    lines, line = [], ''
    face = font(size)
    for char in text:
        if char == '\n' or face.getlength(line+char)>width:
            lines.append(line)
            line = '' if char=='\n' else char
        else:
            line += char
    return lines+[line]


class Panel:
    def __init__(self, project, host=None, model=None):
        self.project, self.host, self.model = project, host, model
        self.cards, self.seen = [], set()
        self.page, self.index, self.option = 'home', 0, 0
        self.card = None
        self.draft, self.note = '', ''
        self.bell = self.muted = self.sending = False
        self.revision = 0
        self.keys = []
        self.active = True
        self.next_poll = 0

    def refresh(self):
        self.next_poll = time.monotonic()+4
        try:
            cards = self.project.cards()
            new = {c.request for c in cards if c.request}
            self.bell = bool(new-self.seen) and not self.muted
            self.seen = new
            changed = cards!=self.cards or not self.active
            self.active = True
        except ERRORS:
            changed, self.active, cards = self.active, False, []
        self.cards = cards
        if self.page=='detail' and self.active:
            latest = next((c for c in cards if c.thread==self.card.thread),None)
            if latest and latest.run == self.card.run:
                try:
                    detail = self.project.detail(latest)
                    changed = detail != self.card
                    if changed:
                        self.card = detail
                        self.option = self.index = 0
                    return changed or self.bell
                except ERRORS:
                    pass
            self.note = '任务已更新，请返回列表重新打开。'
            self.go('note')
            return True
        if self.page=='home':
            self.index = min(self.index, max(0, (len(cards)-1)//4))
        return self.bell or ((self.page=='home' or not self.active) and changed)

    def go(self, page, index=0):
        self.page, self.index = page, index

    def open(self, card):
        self.card = self.project.detail(card)
        self.option = 0
        self.go('detail')

    def edit(self, initial='', new=False):
        if new:
            self.card = None
        self.draft = initial
        self.go('edit')

    def submit(self):
        if self.sending or self.page!='confirm':
            return
        self.sending = True
        self.go('note')
        try:
            self.note = self.project.submit(self.draft, self.card)
        finally:
            self.sending = False
            self.draft = ''
            self.next_poll = 0

    def key(self, text):
        if self.page=='edit':
            self.draft = self.draft[:-1] if text=='⌫' else self.draft+text
            self.draft = self.draft[:500]

    def tap(self, x, y, flush=None):
        for rect, action in self.keys:
            x0,y0,x1,y1 = rect
            if x0<=x<x1 and y0<=y<y1:
                try:
                    if action == 'record':
                        self.go('record')
                        flush()
                        self.draft = (self.draft+' '+dictate(self.host,self.model)).strip()[:500]
                        self.go('edit')
                    else:
                        action()
                except ERRORS as exc:
                    self.note = str(exc) if isinstance(exc,Unavailable) else '操作未确认，请在电脑核对，勿重复发送。'
                    self.go('note')
                return

    def text(self, x, y, value, size=25, color=FG, center=False):
        self.pen.text((x,y), value, fill=color, font=font(size), anchor='mm' if center else 'lm')

    def btn(self, x, y, w, h, label, fn, hot=False, size=24):
        rect = (x,y,x+w,y+h)
        self.pen.rounded_rectangle(rect, min(20,h//3), fill=HOT if hot else TILE)
        self.keys.append((rect,fn))
        if label:
            self.text(x+w//2,y+h//2,label,size,BG if hot else FG,True)

    def back(self, page='home'):
        self.btn(24,703,150,72,'返回',lambda:self.go(page))

    def pages(self, lines, count=10, top=145, size=26):
        last = max(0,(len(lines)-1)//count)
        self.index = min(last,self.index)
        for i,line in enumerate(lines[self.index*count:][:count]):
            self.text(33,top+38*i,line,size)
        if last:
            self.btn(24,535,132,58,'上一页',lambda:self.go(self.page,max(0,self.index-1)),size=21)
            self.text(240,564,f'{self.index+1} / {last+1}',21,SUB,True)
            self.btn(324,535,132,58,'下一页',lambda:self.go(self.page,min(last,self.index+1)),size=21)
        return self.index==last

    def draw(self):
        self.revision = self.revision%0xffffffff+1
        self.keys = []
        image = Image.new('RGB',(480,800),BG)
        self.pen = ImageDraw.Draw(image)
        self.text(25,40,'T3 Pebble',28,HOT)
        short = wrap(Path(self.project.path).name,19,250)[0]
        self.text(180,40,short if self.active else '离线 · 上次快照',19,SUB)
        p = self.page
        if p == 'home':
            self.text(25,105,'手边的任务' if self.active else 'T3 未连接',32)
            self.btn(317,77,139,56,'已静音' if self.muted else '提示音开',
                     lambda:setattr(self,'muted',not self.muted),size=20)
            if not self.cards:
                self.text(26,205,'暂无会话' if self.active else '请检查电脑上的 T3 和项目路径',23,SUB)
            for i,c in enumerate(self.cards[self.index*4:][:4]):
                y=157+115*i
                self.btn(24,y,432,104,'',lambda c=c:self.open(c))
                self.text(44,y+28,c.phase,21,HOT if c.request else SUB)
                self.text(44,y+70,wrap(c.title or '无标题',25,380)[0],25)
            self.text(28,656,f'第 {self.index+1} 页 · {len(self.cards)} 个会话',21,SUB)
            if len(self.cards)>4:
                self.btn(285,628,171,55,'换一页',lambda:self.go('home',(self.index+1)%((len(self.cards)+3)//4)),size=21)
            self.btn(24,704,155,71,'刷新',self.refresh)
            if self.project.write:
                self.btn(193,704,263,71,'＋ 新想法',lambda:self.edit(new=True),True)
            else:
                self.text(240,740,'只读模式',23,SUB)
        elif p=='detail':
            c=self.card
            self.text(29,93,c.phase,24,HOT)
            content = '目标 · '+(c.goal or c.title)+'\n\n'
            if c.request:
                content+='提问 · '+c.question
            elif c.phase=='待处理':
                content+='多项问题或权限操作，请回电脑处理。'
            else:
                content+=('结果摘录' if c.phase=='已完成' else '最新进展')+' · '+(c.update or '暂无文字更新')
            self.pages(wrap(content,26))
            self.back()
            if c.request and self.project.write:
                if c.options:
                    label=c.options[self.option]
                    self.btn(24,607,340,76,'',lambda:self.edit(c.options[self.option]))
                    self.text(40,646,wrap(label,23,300)[0],23)
                    self.btn(374,607,82,76,f'{self.option+1}/{len(c.options)}',
                             lambda:setattr(self,'option',(self.option+1)%len(c.options)),size=21)
                self.btn(194,703,262,72,'自己回答',self.edit,True)
            elif c.phase=='已完成':
                self.text(202,741,'对照目标自行验收',22,SUB)
        elif p=='edit':
            self.text(25,95,'回答问题' if self.card else '新建会话',28)
            for i,line in enumerate(wrap(self.draft or '输入想法，确认后才会发出',24)[-4:]):
                self.text(30,144+34*i,line,24,FG if self.draft else SUB)
            phrases=['继续','第一项','第二项'] if self.card else ['检查改动','补充测试','整理文档']
            for i,label in enumerate(phrases):
                self.btn(23+147*i,287,140,58,label,lambda s=label:self.key(s),size=21)
            for row,chars in enumerate(('1234567890','qwertyuiop','asdfghjkl','zxcvbnm./-')):
                for col,ch in enumerate(chars):
                    self.btn(12+46*col,357+62*row,42,57,ch,lambda s=ch:self.key(s),size=24)
            self.btn(19,612,129,66,'空格',lambda:self.key(' '))
            self.btn(156,612,110,66,'退格',lambda:self.key('⌫'))
            if self.host and self.model:
                self.btn(274,612,185,66,'说 8 秒','record')
            else:
                self.btn(274,612,185,66,'清空',lambda:setattr(self,'draft',''))
            self.back('detail' if self.card else 'home')
            if self.draft.strip():
                self.btn(192,703,264,72,'检查内容',lambda:self.go('confirm'),True)
        elif p=='record':
            self.text(28,225,'正在录音，请说话…',32,HOT)
            self.text(28,301,'录制 8 秒后自动停止并在电脑转写。',22)
            self.text(28,348,'只填入草稿，不会自动发送。',22)
        elif p=='confirm':
            self.text(28,93,'确认回答' if self.card else '确认新建 · 使用项目默认权限',24,HOT)
            target = self.card.question if self.card else self.project.path
            last=self.pages(wrap(target+'\n\n将发送 · '+self.draft,26))
            self.back('edit')
            if last:
                self.btn(193,703,263,72,'发送回答' if self.card else '创建并开始',self.submit,True)
        else:
            for i,line in enumerate(wrap(self.note,26)[:11]):
                self.text(30,156+41*i,line,26)
            self.back()
        return image


def window(panel):
    import tkinter as tk
    from PIL import ImageTk
    root=tk.Tk()
    root.title('T3 Pebble')
    view=tk.Label(root,borderwidth=0,highlightthickness=0)
    view.pack()
    def show():
        view.photo=ImageTk.PhotoImage(panel.draw().resize((360,600),Image.Resampling.LANCZOS))
        view.configure(image=view.photo)
        if panel.bell:
            if sys.platform=='darwin':
                subprocess.Popen(['afplay','-v','0.25',str(ROOT/'docs/notify.wav')])
            else:
                root.bell()
            panel.bell=False
    def poll():
        if time.monotonic()>=panel.next_poll and panel.refresh():
            show()
        root.after(500,poll)
    def click(e):
        panel.tap(e.x*4//3,e.y*4//3)
        show()
    def type_key(e):
        if panel.page=='edit' and (e.keysym=='BackSpace' or e.char and e.char.isprintable()):
            panel.key('⌫' if e.keysym=='BackSpace' else e.char)
            show()
    view.bind('<Button-1>',click)
    root.bind('<Key>',type_key)
    panel.refresh()
    show()
    root.after(500,poll)
    root.mainloop()


def board(panel):
    cmd=ssh(panel.host,'PEBBLE_TONE=/tmp/notify.wav /tmp/t3-pebble --panel')
    cmd.insert(1,'-C')
    proc=subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
    def write(data):
        buf=memoryview(data)
        while buf:
            n=proc.stdin.write(buf)
            if not n:
                raise BrokenPipeError()
            buf=buf[n:]
    def show():
        image=panel.draw()
        write(struct.pack('>4sIB',b'T3B1',panel.revision,panel.bell)+image.tobytes())
        panel.bell=False
    try:
        panel.refresh()
        show()
        while proc.poll() is None:
            if select.select([proc.stdout],[],[],1)[0]:
                line=proc.stdout.readline(64)
                if not line:break
                parts=line.split()
                if len(parts)!=3 or not all(p.isdigit() for p in parts):break
                revision,x,y=map(int,parts)
                if revision==panel.revision:
                    panel.tap(x,y,show)
                show()
            if time.monotonic()>=panel.next_poll:
                if panel.refresh():show()
                else:write(struct.pack('>4sIB',b'T3B1',0,2))
    finally:
        proc.stdin.close()
        if proc.wait(timeout=8):
            raise SystemExit('板端连接中断，请检查 SSH 和显示设备。')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description='T3 Pebble · 项目助手')
    parser.add_argument('--project',required=True,help='T3 已有项目的目录')
    parser.add_argument('--allow-send',action='store_true',help='允许确认后回答和新建会话')
    parser.add_argument('--ssh',help='已经验证主机密钥的板端 SSH 目标')
    parser.add_argument('--voice-model',type=Path,help='可选，本机 whisper.cpp 多语言模型')
    args=parser.parse_args()
    if args.voice_model and not (args.ssh and args.voice_model.is_file() and args.allow_send):
        parser.error('语音需要 --ssh、--allow-send 和本机模型文件')
    panel=Panel(Project(args.project,args.allow_send),args.ssh,args.voice_model)
    if args.ssh:board(panel)
    else:window(panel)

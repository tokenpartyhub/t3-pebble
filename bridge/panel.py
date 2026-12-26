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
    from .language import prefer_english
    from .companion import Project, Unavailable, dictate, ssh
else:
    from language import prefer_english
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


# Only UI labels and known status codes are translated. Keep task content verbatim.
ENGLISH = {
    '发送结果未知，请先在 T3 核对，勿重复发送。': 'Delivery unknown. Check T3 before sending again.',
    '无法读取 T3，请检查命令行和项目。': 'Cannot read T3. Check the CLI and project.',
    '待处理': 'Needs review',
    '已完成': 'Done',
    '已中断': 'Interrupted',
    '工作中': 'Working',
    '最近': 'Recent',
    '等你回答': 'Your call',
    '任务已更新，请重新打开。': 'Task changed. Please reopen it.',
    '当前是只读模式。': 'Read-only mode.',
    '请输入 1 到 500 个字符。': 'Enter 1 to 500 characters.',
    'T3 已返回新会话。请在列表查看进展。': 'New session created. Check the task list for progress.',
    '结果未知，请刷新列表核对，勿重复发送。': 'Result unknown. Refresh the list before sending again.',
    '只能回答等待中的单个问题。': 'You can only reply to one pending question at a time.',
    '问题已更新或失效，没有发送。': 'The question changed or expired. Nothing was sent.',
    'T3 未确认接收，请回电脑核对。': 'T3 did not confirm receipt. Check your computer.',
    '命令已提交，原问题已标记为已解决。': 'Reply submitted. T3 marked the question as resolved.',
    '命令已提交，结果仍待核对。请勿重复提交。': 'Submitted. Check the result on your computer. Do not send it again.',
    '请使用 SSH 主机别名或 user@host。': 'Use an SSH host alias or user@host.',
    '未录到有效音频。': 'No usable audio was recorded.',
    '任务已更新，请返回列表重新打开。': 'Task changed. Reopen it from the task list.',
    '操作未确认，请在电脑核对，勿重复发送。': 'Unconfirmed. Check your computer before sending again.',
    '返回': 'Back',
    '上一页': 'Previous',
    '下一页': 'Next',
    '离线 · 上次快照': 'Offline · Last sync',
    '手边的任务': 'Your tasks',
    'T3 未连接': 'T3 offline',
    '已静音': 'Muted',
    '提示音开': 'Sound on',
    '暂无会话': 'No sessions',
    '请检查电脑上的 T3 和项目路径': 'Check T3 and the project path.',
    '无标题': 'Untitled',
    '换一页': 'Next page',
    '刷新': 'Refresh',
    '＋ 新想法': '+ New idea',
    '只读模式': 'Read only',
    '目标 · ': 'Goal · ',
    '提问 · ': 'Question · ',
    '多项问题或权限操作，请回电脑处理。': 'For multiple questions or approvals, use your computer.',
    '结果摘录': 'Result',
    '最新进展': 'Latest',
    '暂无文字更新': 'No text yet',
    '自己回答': 'Write a reply',
    '对照目标自行验收': 'Compare with goal',
    '回答问题': 'Reply',
    '新建会话': 'New session',
    '输入想法，确认后才会发出': 'Type a draft, then confirm.',
    '继续': 'Continue',
    '第一项': 'Option 1',
    '第二项': 'Option 2',
    '检查改动': 'Review edits',
    '补充测试': 'Add tests',
    '整理文档': 'Edit docs',
    '空格': 'Space',
    '退格': 'Delete',
    '说 8 秒': 'Speak 8 sec',
    '清空': 'Clear',
    '检查内容': 'Review',
    '正在录音，请说话…': 'Listening…',
    '录制 8 秒后自动停止并在电脑转写。': '8 seconds, then local transcription.',
    '只填入草稿，不会自动发送。': 'Draft only. Confirm before sending.',
    '确认回答': 'Review reply',
    '确认新建 · 使用项目默认权限': 'New task · Project permissions',
    '将发送 · ': 'To send · ',
    '发送回答': 'Send reply',
    '创建并开始': 'Start task',
}


class Panel:
    def tr(self, label):
        return ENGLISH.get(label, label) if self.en else label

    def __init__(self, project, host=None, model=None, english=None):
        self.project, self.host, self.model = project, host, model
        self.cards, self.seen = [], set()
        self.en = prefer_english() if english is None else english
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
            self.note = self.tr('任务已更新，请返回列表重新打开。')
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
                        self.draft = (self.draft+' '+dictate(self.host,self.model,'en' if self.en else 'zh')).strip()[:500]
                        self.go('edit')
                    else:
                        action()
                except ERRORS as exc:
                    self.note = str(exc) if isinstance(exc,Unavailable) else self.tr('操作未确认，请在电脑核对，勿重复发送。')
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
        self.btn(24,703,150,72,self.tr('返回'),lambda:self.go(page))

    def pages(self, lines, count=10, top=145, size=26):
        last = max(0,(len(lines)-1)//count)
        self.index = min(last,self.index)
        for i,line in enumerate(lines[self.index*count:][:count]):
            self.text(33,top+38*i,line,size)
        if last:
            self.btn(24,535,132,58,self.tr('上一页'),lambda:self.go(self.page,max(0,self.index-1)),size=21)
            self.text(240,564,f'{self.index+1} / {last+1}',21,SUB,True)
            self.btn(324,535,132,58,self.tr('下一页'),lambda:self.go(self.page,min(last,self.index+1)),size=21)
        return self.index==last

    def draw(self):
        self.revision = self.revision%0xffffffff+1
        self.keys = []
        image = Image.new('RGB',(480,800),BG)
        self.pen = ImageDraw.Draw(image)
        self.text(25,40,'T3 Pebble',28,HOT)
        short = wrap(Path(self.project.path).name,19,176)[0]
        self.text(180,40,short if self.active else self.tr('离线 · 上次快照'),19,SUB)
        p = self.page
        if p == 'home':
            self.btn(365,10,91,54,'中文' if self.en else 'EN',
                     lambda:setattr(self,'en',not self.en),size=19)
            self.text(25,105,self.tr('手边的任务') if self.active else self.tr('T3 未连接'),32)
            self.btn(317,77,139,56,self.tr('已静音') if self.muted else self.tr('提示音开'),
                     lambda:setattr(self,'muted',not self.muted),size=20)
            if not self.cards:
                self.text(26,205,self.tr('暂无会话') if self.active else self.tr('请检查电脑上的 T3 和项目路径'),23,SUB)
            for i,c in enumerate(self.cards[self.index*4:][:4]):
                y=157+115*i
                self.btn(24,y,432,104,'',lambda c=c:self.open(c))
                self.text(44,y+28,self.tr(c.phase),21,HOT if c.request else SUB)
                self.text(44,y+70,wrap(c.title or self.tr('无标题'),25,380)[0],25)
            count = len(self.cards)
            page = f'第 {self.index+1} 页 · {count} 个会话'
            if self.en:
                unit = 'task' if count == 1 else 'tasks'
                page = f'Page {self.index+1} · {count} {unit}'
            self.text(28,656,page,21,SUB)
            if len(self.cards)>4:
                self.btn(285,628,171,55,self.tr('换一页'),lambda:self.go('home',(self.index+1)%((len(self.cards)+3)//4)),size=21)
            self.btn(24,704,155,71,self.tr('刷新'),self.refresh)
            if self.project.write:
                self.btn(193,704,263,71,self.tr('＋ 新想法'),lambda:self.edit(new=True),True)
            else:
                self.text(240,740,self.tr('只读模式'),23,SUB)
        elif p=='detail':
            c=self.card
            self.text(29,93,self.tr(c.phase),24,HOT)
            content = self.tr('目标 · ')+(c.goal or c.title)+'\n\n'
            if c.request:
                content+=self.tr('提问 · ')+c.question
            elif c.phase=='待处理':
                content+=self.tr('多项问题或权限操作，请回电脑处理。')
            else:
                content+=(self.tr('结果摘录') if c.phase=='已完成' else self.tr('最新进展'))+' · '+(c.update or self.tr('暂无文字更新'))
            self.pages(wrap(content,26))
            self.back()
            if c.request and self.project.write:
                if c.options:
                    label=c.options[self.option]
                    self.btn(24,607,340,76,'',lambda:self.edit(c.options[self.option]))
                    self.text(40,646,wrap(label,23,300)[0],23)
                    self.btn(374,607,82,76,f'{self.option+1}/{len(c.options)}',
                             lambda:setattr(self,'option',(self.option+1)%len(c.options)),size=21)
                self.btn(194,703,262,72,self.tr('自己回答'),self.edit,True)
            elif c.phase=='已完成':
                self.text(202,741,self.tr('对照目标自行验收'),22,SUB)
        elif p=='edit':
            self.text(25,95,self.tr('回答问题') if self.card else self.tr('新建会话'),28)
            for i,line in enumerate(wrap(self.draft or self.tr('输入想法，确认后才会发出'),24)[-4:]):
                self.text(30,144+34*i,line,24,FG if self.draft else SUB)
            phrases=[self.tr('继续'),self.tr('第一项'),self.tr('第二项')] if self.card else [self.tr('检查改动'),self.tr('补充测试'),self.tr('整理文档')]
            for i,label in enumerate(phrases):
                self.btn(23+147*i,287,140,58,label,lambda s=label:self.key(s),size=21)
            for row,chars in enumerate(('1234567890','qwertyuiop','asdfghjkl','zxcvbnm./-')):
                for col,ch in enumerate(chars):
                    self.btn(12+46*col,357+62*row,42,57,ch,lambda s=ch:self.key(s),size=24)
            self.btn(19,612,129,66,self.tr('空格'),lambda:self.key(' '))
            self.btn(156,612,110,66,self.tr('退格'),lambda:self.key('⌫'))
            if self.host and self.model:
                self.btn(274,612,185,66,self.tr('说 8 秒'),'record')
            else:
                self.btn(274,612,185,66,self.tr('清空'),lambda:setattr(self,'draft',''))
            self.back('detail' if self.card else 'home')
            if self.draft.strip():
                self.btn(192,703,264,72,self.tr('检查内容'),lambda:self.go('confirm'),True)
        elif p=='record':
            self.text(28,225,self.tr('正在录音，请说话…'),32,HOT)
            self.text(28,301,self.tr('录制 8 秒后自动停止并在电脑转写。'),22)
            self.text(28,348,self.tr('只填入草稿，不会自动发送。'),22)
        elif p=='confirm':
            self.text(28,93,self.tr('确认回答') if self.card else self.tr('确认新建 · 使用项目默认权限'),24,HOT)
            target = self.card.question if self.card else self.project.path
            last=self.pages(wrap(target+'\n\n'+self.tr('将发送 · ')+self.draft,26))
            self.back('edit')
            if last:
                self.btn(193,703,263,72,self.tr('发送回答') if self.card else self.tr('创建并开始'),self.submit,True)
        else:
            for i,line in enumerate(wrap(self.tr(self.note),26)[:11]):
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
    def local(zh, en):
        return en if use_english else zh

    use_english = prefer_english()
    parser=argparse.ArgumentParser(description=local('T3 Pebble · 项目助手', 'T3 Pebble · Project companion'))
    parser.add_argument('--project',required=True,help=local('T3 已有项目的目录', 'Path to an existing T3 project'))
    parser.add_argument('--allow-send',action='store_true',help=local('允许确认后回答和新建会话', 'Enable replies and new sessions after confirmation'))
    parser.add_argument('--ssh',help=local('已经验证主机密钥的板端 SSH 目标', 'Board SSH destination with a verified host key'))
    parser.add_argument('--voice-model',type=Path,help=local('可选，本机 whisper.cpp 多语言模型', 'Optional local multilingual whisper.cpp model'))
    args=parser.parse_args()
    if args.voice_model and not (args.ssh and args.voice_model.is_file() and args.allow_send):
        parser.error(local('语音需要 --ssh、--allow-send 和本机模型文件', 'Voice requires --ssh, --allow-send and a local model file'))
    panel=Panel(Project(args.project,args.allow_send),args.ssh,args.voice_model,english=use_english)
    if args.ssh:board(panel)
    else:window(panel)

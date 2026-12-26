// In-memory examples only. No API, microphone, browser storage or live project.
(() => {
  const get = id => document.getElementById(id);
  const hand = get('hand'), notice = get('notice');
  const tone = new Audio('notify.wav');
  let reply = '', draft = '', idea = '', pending = true;
  const job = '给报告增加导出功能';
  const question = '首版优先支持哪种格式？';
  const node = (tag, text, cls='', parent=hand) => {
    const el = document.createElement(tag);
    el.textContent = text;
    el.className = cls;
    parent.append(el);
    return el;
  };
  function button(text, fn, cls='', parent=hand) {
    const el = node('button', text, cls, parent);
    el.onclick = fn;
    return el;
  }
  function header(text) {
    hand.replaceChildren();
    hand.scrollTop = 0;
    const bar = node('div','T3 Pebble','top');
    node('small','示例项目','',bar);
    node('h3',text);
  }
  function result(tag, body) {
    const box = node('div','','result');
    node('span',tag,'tag',box);
    node('span',body,'',box);
  }
  function task(title, phase, fn) {
    const btn = button('',fn);
    node('span',phase,phase==='等你回答' ? 'tag hot' : 'tag',btn);
    node('span',title,'',btn);
  }
  function home() {
    header('手边的任务');
    if (idea) task(idea.slice(0,12)+(idea.length>12?'…':''),'新会话 · 已排队',()=>detail('new'));
    task(job,pending?'等你回答':'工作中',()=>pending ? ask() : detail('reply'));
    task('检查下单流程','工作中',()=>detail('work'));
    task('修复小屏菜单遮挡','已完成',()=>detail('done'));
    button('＋ 新想法',()=>edit(true,''),'primary bottom');
  }
  function detail(which) {
    if (which==='done') {
      header('已完成 · 等你验收');
      result('原始目标','手机上展开菜单时，不能挡住结算按钮。');
      result('结果摘录','已调整菜单高度。320 和 390 像素宽度下，结算按钮可以点到。还没测横屏。');
      notice.textContent='这是示例结果。已完成表示任务已结束，是否合意由你判断。';
    } else {
      header(which==='new'?'已排队':'工作中');
      result('任务目标',which==='work'?'找出订单页点击两次可能重复下单的原因。':which==='new'?idea:job);
      result('最新进展',which==='work'?'已复现重复提交，正在给下单按钮加入等待状态。':which==='new'?'新会话已在演示中创建。':'已收到你的选择，正在按下方要求处理。');
      if(which==='reply')result('你的回答',reply);
    }
    button('返回任务',home,'bottom');
  }
  function ask() {
    header('等你回答');
    result(job,question);
    ['Excel 工作簿','CSV 表格'].forEach(v=>button(v,()=>edit(false,v)));
    button('自己回答',()=>edit(false,''));
    button('返回任务',home,'bottom');
  }
  function edit(isNew, value) {
    header(isNew?'新想法':'回答问题');
    node('p',isNew?'给示例项目开一个新会话。':question);
    const input = node('textarea','');
    input.maxLength=120;
    input.value=value;
    input.placeholder=isNew?'例如，给报告加一个月度趋势图':'写下你的回答';
    input.setAttribute('aria-label',isNew?'新会话任务':'回答内容');
    if (isNew) button('填入示例想法',()=>{input.value='给月报加一个趋势图，标出增长最快的一周。';});
    const row=node('div','','row bottom');
    button('返回',isNew?home:ask,'',row);
    button('检查内容',()=>{
      draft=input.value.trim();
      if(!draft){input.focus();return;}
      header(isNew?'确认新建':'确认回答');
      result(isNew?'项目':'原问题',isNew?'示例项目':question);
      result('将发送',draft);
      const actions=node('div','','row bottom');
      button('修改',()=>edit(isNew,draft),'',actions);
      button(isNew?'创建并开始':'发送回答',()=>{
        if (isNew) idea=draft;
        else {reply=draft;pending=false;}
        notice.textContent=isNew?'演示已新建会话。没有向真实项目发送任何内容。':'模拟回答已收到，工作继续。';
        home();
      },'primary',actions);
    },'primary',row);
  }
  document.querySelectorAll('[data-open]').forEach(btn=>btn.onclick=()=>{
    if(btn.dataset.open==='idea') edit(true,'');
    else if(btn.dataset.open==='done') detail('done');
    else {
      pending=true;
      notice.textContent='模拟新提问 · 选择或填写答案，再确认发送。';
      tone.currentTime=0;
      tone.play().catch(()=>{notice.textContent='已模拟提问，浏览器未播放提示音。';});
      ask();
    }
  });
  function mode(rich) {
    get('rich').setAttribute('aria-pressed',rich);
    get('simple').setAttribute('aria-pressed',!rich);
    get('quick').hidden=notice.hidden=hand.hidden=!rich;
    get('basic').hidden=document.querySelector('canvas').hidden=rich;
    document.querySelector('.demo-copy h2').textContent=rich?'从一个待答问题开始。':'只看数量，提问才响。';
    document.querySelector('.demo-copy h2 + p').textContent=rich?
      '点小屏里的任务卡，选一个答案，确认后看看会话如何继续。也可以打开完成的任务，对照原来的目标看结果。':
      '极简模式只显示匿名编号。点「知道了」可收起提醒，仍需回电脑回答。';
    document.querySelector('.facts').hidden=!rich;
    if(rich)home();
  }
  get('rich').onclick=()=>mode(true);
  get('simple').onclick=()=>mode(false);
  home();
})();

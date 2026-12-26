// This demonstration is entirely in memory. Drafts never leave the page.
(() => {
  const hand = document.getElementById('hand');
  const notice = document.getElementById('notice');
  const scenes = document.querySelectorAll('[data-scene]');
  const question = '月报要导出成哪种格式？';
  const goal = '按周汇总销售额，标出增长最快的一周。';
  let answer = '';
  let idea = '';
  let phase = 'ask';
  let current = 'ask';
  const pair = document.querySelector('.pair');
  const activity = document.getElementById('activity');
  const sync = document.getElementById('sync');
  let timers = [];

  function agent(status, prompt, steps, message, direction='out', job='整理销售月报') {
    pair.dataset.direction = direction;
    document.getElementById('job').textContent = job;
    document.getElementById('phase').textContent = status;
    document.getElementById('prompt').textContent = prompt;
    activity.replaceChildren();
    steps.forEach((text, i) => {
      const active = i===steps.length-1 && status!=='已完成';
      node('p',text,active ? 'live' : '',activity);
    });
    sync.textContent = message;
  }

  function node(tag, text, cls='', parent=hand) {
    const el = document.createElement(tag);
    el.textContent = text;
    el.className = cls;
    parent.append(el);
    return el;
  }

  function button(label, fn, cls='', parent=hand) {
    const el = node('button',label,cls,parent);
    el.type = 'button';
    el.onclick = fn;
    return el;
  }

  function scene(name) {
    timers.forEach(clearTimeout);
    timers = [];
    current = name;
    pair.dataset.state = name;
    for (const tab of scenes) tab.setAttribute('aria-pressed',tab.dataset.scene === name);
  }

  function header(title, showHome=true) {
    quietDisplay.hide();
    hand.hidden = false;
    const keyboard = hand.contains(document.activeElement) && document.activeElement.matches(':focus-visible');
    hand.replaceChildren();
    hand.scrollTop = 0;
    const bar = node('div','T3 Pebble','top');
    if (showHome) button('任务列表',home,'',bar);
    const heading = node('h3',title);
    if (keyboard) {
      heading.tabIndex = -1;
      heading.focus({ preventScroll:true });
    }
    notice.textContent = title;
  }

  function result(tag, text, scroll=false) {
    const box = node('div','',scroll ? 'result scroll' : 'result');
    node('span',tag,'tag',box);
    node('span',text,'',box);
  }

  function task(title, status, fn) {
    const el = button('',fn);
    node('span',status,status==='等你回答' ? 'tag hot' : 'tag',el);
    node('span',title,'',el);
  }

  function home() {
    scene('home');
    agent('已连接','销售分析',['项目已连接','正在同步会话'],'在小屏上选择一个任务。','idle','项目会话');
    header('手边的任务',false);
    const status = {ask:'等你回答', progress:'工作中', done:'已完成'};
    task('整理销售月报',status[phase],()=>open(phase));
    if (idea) task(idea.slice(0,11)+(idea.length>11?'…':''),'新会话 · 已排队',receipt);
    else node('p','点开月报，查看最新进展。','hint');
    button('＋ 新想法',()=>edit(true,''),'primary bottom');
  }

  function ask() {
    scene('ask');
    phase = 'ask';
    agent('等你回答',goal,['读取四周的销售数据','确认月报的导出格式'],question);
    answer = '';
    header('等你回答');
    node('span','整理销售月报','hint');
    node('p',question.replace('哪种','\n哪种'),'question');
    button('Excel',()=>review(false,'Excel'),'choice primary');
    button('CSV',()=>review(false,'CSV'),'choice');
    button('自己回答',()=>edit(false,''),'custom');
  }

  function progress() {
    scene('progress');
    phase = 'progress';
    header('正在整理月报');
    if (answer) result('你的回答',answer,true);
    else result('任务目标',goal);
    const update = node('p','正在汇总四周的销售额。','hint');
    const meter = node('div','','meter');
    const fill = node('i','','',meter);
    button('看看完成后的结果',done,'primary bottom');

    const ack = answer ? '收到回复 · '+answer.slice(0,28) : '正在汇总销售记录。';
    agent('工作中',goal,['读取销售数据','汇总每周销售额'],ack,answer ? 'in' : 'idle');
    timers = [
      setTimeout(()=>{
        fill.style.width='48%';
        update.textContent='正在比较每周的增长率。';
        agent('工作中',goal,['读取销售数据','汇总每周销售额','计算增长率'],'已汇总四周数据，正在计算增长率。');
      },1500),
      setTimeout(()=>{
        fill.style.width='90%';
        update.textContent='第三周增长最快，正在导出月报。';
        agent('工作中',goal,['汇总每周销售额','比较增长率','导出月报'],'已找到增长最快的一周。');
      },3200),
      setTimeout(done,5100)
    ];
  }

  function done() {
    scene('done');
    phase = 'done';
    const format = ['Excel','CSV'].includes(answer) ? answer+' ' : '';
    const summary = '第三周增长最快，从 8 万元升至 10 万元，增长 25%。';
    agent('已完成',goal,['汇总四周销售额','标记第三周的增长','导出'+format+'月报'],'月报已完成，结果已送到小屏。');
    header('月报已完成');
    result('原始目标',goal);
    const chart = node('div','','weekly');
    chart.setAttribute('role','img');
    chart.setAttribute('aria-label','第一周 7 万，第二周 8 万，第三周 10 万，第四周 11 万');
    for (const value of [7,8,10,11]) {
      const bar = node('i','','',chart);
      bar.dataset.value=value+'万';
      bar.style.height=100*value/11+'%';
    }
    node('p','已导出'+format+'月报。'+summary,'hint');
    button('＋ 给 AI 一个新任务',()=>edit(true,''),'primary bottom');
  }

  function edit(isNew, text) {
    if (isNew) {
      scene('idea');
      agent('等待输入','销售分析',['已选定项目','等待你的新任务'],'在小屏上写下想法，确认后才会发出。','idle','新会话');
    }
    header(isNew ? '新想法' : '自己回答');
    node('p',isNew ? '给示例项目开一个新会话。' : question,'hint');
    const input = node('textarea','');
    input.value = text;
    input.maxLength = 120;
    input.placeholder = isNew ? '想让 AI 做什么？' : '写下你的回答';
    input.setAttribute('aria-label',input.placeholder);
    input.oninput = () => input.setCustomValidity('');
    if (isNew) button('填入示例想法',()=>{
      input.value='把四周的销售趋势画成一张折线图。';
      input.setCustomValidity('');
    });
    const row = node('div','','row bottom');
    button('返回',isNew ? home : ask,'',row);
    button('检查内容',()=>{
      const draft = input.value.trim();
      if (draft) review(isNew,draft);
      else {
        input.setCustomValidity(isNew ? '请先写一个想法。' : '请先写下回答。');
        input.reportValidity();
      }
    },'primary',row);
  }

  function review(isNew, text) {
    header(isNew ? '确认新建' : '确认回答');
    result(isNew ? '项目' : '原问题',isNew ? '销售分析' : question);
    result('将发送',text,true);
    const row=node('div','','row bottom');
    button('修改',()=>edit(isNew,text),'',row);
    button(isNew ? '创建并开始' : '发送回答',()=>{
      if (isNew) {
        idea=text;
        receipt();
      } else {
        answer=text;
        progress();
      }
    },'primary',row);
  }

  function receipt() {
    scene('idea');
    agent('已排队',idea,['收到新任务','新会话已创建','等待执行'],'已在销售分析项目中创建会话。','in','新会话');
    header('新会话已创建');
    result('销售分析 · 已排队',idea,true);
    node('p','示例任务只在这里显示。','hint');
    button('查看任务列表',home,'primary bottom');
  }

  async function quiet() {
    scene('quiet');
    agent('已连接','仅同步数量和编号',['两个会话工作中','一个会话等你回答'],'只显示匿名状态，回电脑回答。','out','极简提醒');
    hand.hidden = true;
    notice.textContent = '两个会话工作中，一个在等待回答。极简模式只显示匿名状态。';
    try {
      await quietDisplay.show();
    } catch {
      if (current!=='quiet') return;
      header('暂时无法加载');
      node('p','请检查网络后再试。');
      button('重新加载',quiet,'primary bottom');
    }
  }

  function open(name) {
    const actions = {ask,progress,done,idea:()=>edit(true,''),quiet};
    actions[name]();
  }

  document.querySelector('.signal').onclick = ask;
  for (const tab of scenes) tab.onclick = () => open(tab.dataset.scene);
  document.getElementById('reset').onclick = () => {
    idea='';
    ask();
  };
  ask();
})();

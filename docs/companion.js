// This demonstration is entirely in memory. Drafts never leave the page.
(() => {
  const hand = document.getElementById('hand');
  const notice = document.getElementById('notice');
  const scenes = document.querySelectorAll('[data-scene]');
  const question = '第三周退款 3 万元，销售额怎么算？';
  const goal = '汇总这四周的销售额，标出最高的一周。';
  const gross = [7, 8, 10, 9];
  const refunds = [0, 0, 3, 0];
  const weeks = ['第一周','第二周','第三周','第四周'];
  const net = '扣除退款', orders = '按下单额';
  // Both paths run locally. The demo never infers a rule from free text.
  function report(rule) {
    const values = gross.map((amount, i) => rule===net ? amount-refunds[i] : amount);
    const peak = Math.max(...values);
    const winner = values.indexOf(peak);
    return { values, winner, headline: weeks[winner]+'最高，'+peak+' 万元' };
  }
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
    const status = {ask:'等你回答', progress:'工作中', done:'已完成', custom:'示例预览'};
    task('整理销售月报',status[phase],()=>open(phase));
    if (idea) task(idea.slice(0,11)+(idea.length>11?'…':''),'新会话 · 已排队',receipt);
    else node('p','点开月报，查看最新进展。','hint');
    button('＋ 新想法',()=>edit(true,''),'primary bottom');
  }

  function ask() {
    scene('ask');
    phase = 'ask';
    answer = '';
    agent('等你回答',goal,['四周下单额分别为 7、8、10、9 万元','第三周有 3 万元退款','等你确认计算方式'],question);
    header('等你回答');
    node('span','销售月报 · 第三周下单 10 万元','hint');
    node('p',question.replace('，','，\n'),'question');
    button(net,()=>review(false,net),'choice primary');
    button(orders,()=>review(false,orders),'choice');
    button('自己回答',()=>edit(false,''),'custom');
  }

  function progress() {
    const rule = [orders, net].includes(answer) ? answer : orders;
    scene('progress');
    phase = 'progress';
    header('正在整理月报');
    result(rule===answer ? '你的选择' : '示例计算方式',rule);
    node('p',rule===net ? '第三周扣掉 3 万元，计入 7 万元。' : '第三周按下单额计入 10 万元。','hint');
    const meter = node('div','','meter');
    const fill = node('i','','',meter);
    button('直接看结果',done,'primary bottom');
    const confirmed = rule===answer;
    agent('工作中',goal,['确认计算方式','重新汇总四周销售额'],
      confirmed ? '收到，'+rule+'。继续做月报。' : '示例按下单额计算。', confirmed ? 'in' : 'idle');
    timers = [
      setTimeout(()=>{
        fill.style.width='75%';
        agent('工作中',goal,['按「'+rule+'」汇总','比较四周的销售额'],'正在标出最高的一周。');
      },1000),
      setTimeout(done,2500)
    ];
  }

  function done() {
    const rule = [orders, net].includes(answer) ? answer : orders;
    scene('done');
    phase = 'done';
    const {values, winner, headline} = report(rule);
    const other = rule===net ? orders : net;
    agent('已完成',goal,['计算方式 · '+rule,'第三周计入 '+values[2]+' 万元',headline],
      '如果改为「'+other+'」，'+report(other).headline+'。');
    header(headline);
    result('原始目标',goal);
    const chart = node('div','','weekly');
    chart.setAttribute('role','img');
    chart.setAttribute('aria-label',values.map((v,i)=>weeks[i]+v+'万元').join('，'));
    values.forEach((value,i)=>{
      const bar = node('i','',i===winner ? 'highest' : '',chart);
      bar.dataset.value=value+'万';
      bar.style.height=100*value/Math.max(...gross)+'%';
    });
    node('p',rule+' · 第一至第四周','hint');
    button('换个答案试试',ask,'primary bottom');
    button('＋ 新任务',()=>edit(true,''),'custom');
  }

  function customReceipt() {
    scene('ask');
    phase = 'custom';
    agent('示例预览',goal,['已确认回答内容','演示在这里结束'],'自定义回答只在本页预览，没有发送。','idle');
    header('你的回答');
    result('仅供预览',answer,true);
    node('p','网页不会调用 AI。选择预设答案，可以看到两种计算结果。','hint');
    button('返回选项',ask,'primary bottom');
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
        if (text===net || text===orders) progress();
        else customReceipt();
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
    const actions = {ask,progress,done,custom:customReceipt,idea:()=>edit(true,''),quiet};
    actions[name]();
  }

  document.querySelectorAll('a[href="#demo"]').forEach(link=>link.onclick = ask);
  for (const tab of scenes) tab.onclick = () => open(tab.dataset.scene);
  document.getElementById('reset').onclick = () => {
    idea='';
    ask();
  };
  ask();
})();

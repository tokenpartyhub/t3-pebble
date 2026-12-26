// This demonstration is entirely in memory. Drafts never leave the page.
(() => {
  const hand = document.getElementById('hand');
  const notice = document.getElementById('notice');
  const scenes = document.querySelectorAll('[data-scene]');
  const question = t('第三周退款 3 万元，销售额怎么算？', 'Week 3 had ¥30k in refunds. Deduct them?');
  const goal = t('汇总这四周的销售额，标出最高的一周。', 'Add up sales and highlight the best week.');
  const gross = [7, 8, 10, 9];
  const refunds = [0, 0, 3, 0];
  const money = value => english ? '¥'+(value*10)+'k' : value+' 万元';
  const weeks = [t('第一周', 'Week 1'),t('第二周', 'Week 2'),t('第三周', 'Week 3'),t('第四周', 'Week 4')];
  const net = t('扣除退款', 'Deduct refunds'), orders = t('按下单额', 'Use gross sales');
  // Both paths run locally. The demo never infers a rule from free text.
  function report(rule) {
    const values = gross.map((amount, i) => rule===net ? amount-refunds[i] : amount);
    const peak = Math.max(...values);
    const winner = values.indexOf(peak);
    return { values, winner, headline: english ? weeks[winner]+' leads · '+money(peak) : weeks[winner]+'最高，'+money(peak) };
  }
  let answer = '';
  let idea = '';
  let phase = 'ask';
  let current = 'ask';
  const pair = document.querySelector('.pair');
  const activity = document.getElementById('activity');
  const sync = document.getElementById('sync');
  let timers = [];

  function agent(status, prompt, steps, message, direction='out', job=t('整理销售月报', 'Monthly sales')) {
    pair.dataset.direction = direction;
    document.getElementById('job').textContent = job;
    document.getElementById('phase').textContent = status;
    document.getElementById('prompt').textContent = prompt;
    activity.replaceChildren();
    steps.forEach((text, i) => {
      const active = i===steps.length-1 && status!==t('已完成', 'Done');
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
    if (showHome) button(t('任务列表', 'Tasks'),home,'',bar);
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
    node('span',status,status===t('等你回答', 'Your call') ? 'tag hot' : 'tag',el);
    node('span',title,'',el);
  }

  function home() {
    scene('home');
    agent(t('已连接', 'Online'),t('销售分析', 'Sales'),[t('项目已连接', 'Project connected'),t('正在同步会话', 'Syncing sessions')],t('在小屏上选择一个任务。', 'Pick a task on Pebble.'),'idle',t('项目会话', 'Sessions'));
    header(t('手边的任务', 'Your tasks'),false);
    const status = {ask:t('等你回答', 'Your call'), progress:t('工作中', 'Working'), done:t('已完成', 'Done'), custom:t('示例预览', 'Preview')};
    task(t('整理销售月报', 'Monthly sales'),status[phase],()=>open(phase));
    if (idea) task(idea.slice(0,11)+(idea.length>11?'…':''),t('新会话 · 已排队', 'New session · Queued'),receipt);
    else node('p',t('点开月报，查看最新进展。', 'Tap Monthly sales for an update.'),'hint');
    button(t('＋ 新想法', '+ New idea'),()=>edit(true,''),'primary bottom');
  }

  function ask() {
    scene('ask');
    phase = 'ask';
    answer = '';
    agent(t('等你回答', 'Your call'),goal,[t('四周下单额分别为 7、8、10、9 万元', 'Gross sales · ¥70k, ¥80k, ¥100k, ¥90k'),t('第三周有 3 万元退款', 'Week 3 refunds · ¥30k'),t('等你确认计算方式', 'Waiting for a decision')],question);
    header(t('等你回答', 'Your call'));
    node('span',t('销售月报 · 第三周下单 10 万元', 'Week 3 · ¥100k in orders'),'hint');
    node('p',english ? question : question.replace('，','，\n'),'question');
    button(net,()=>review(false,net),'choice primary');
    button(orders,()=>review(false,orders),'choice');
    button(t('自己回答', 'Write a reply'),()=>edit(false,''),'custom');
  }

  function progress() {
    const rule = [orders, net].includes(answer) ? answer : orders;
    scene('progress');
    phase = 'progress';
    header(t('正在整理月报', 'Making the report'));
    result(rule===answer ? t('你的选择', 'Your choice') : t('示例计算方式', 'Example'),rule);
    node('p',rule===net ? t('第三周扣掉 3 万元，计入 7 万元。', 'After refunds, week 3 is down to ¥70k.') : t('第三周按下单额计入 10 万元。', 'Week 3 stays at ¥100k before refunds.'),'hint');
    const meter = node('div','','meter');
    const fill = node('i','','',meter);
    button(t('直接看结果', 'See results'),done,'primary bottom');
    const confirmed = rule===answer;
    agent(t('工作中', 'Working'),goal,[t('确认计算方式', 'Method confirmed'),t('重新汇总四周销售额', 'Updating all four weeks')],
      confirmed ? t('收到，'+rule+'。继续做月报。', 'Got it. '+rule+'. Updating the report.') : t('示例按下单额计算。', 'This example uses gross sales.'), confirmed ? 'in' : 'idle');
    timers = [
      setTimeout(()=>{
        fill.style.width='75%';
        agent(t('工作中', 'Working'),goal,[t('按「'+rule+'」汇总', 'Method · '+rule),t('比较四周的销售额', 'Comparing weekly sales')],t('正在标出最高的一周。', 'Finding the best week.'));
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
    agent(t('已完成', 'Done'),goal,[t('计算方式 · ', 'Method · ')+rule,t('第三周计入 ', 'Week 3 · ')+money(values[2]),headline],
      t('如果改为「'+other+'」，', 'With “'+other+'”, ')+report(other).headline+t('。', '.'));
    header(headline);
    result(t('原始目标', 'Goal'),goal);
    const chart = node('div','','weekly');
    chart.setAttribute('role','img');
    chart.setAttribute('aria-label',values.map((v,i)=>weeks[i]+' '+money(v)).join(t('，', ', ')));
    values.forEach((value,i)=>{
      const bar = node('i','',i===winner ? 'highest' : '',chart);
      bar.dataset.value=english ? (value*10)+'k' : value+'万';
      bar.style.height=100*value/Math.max(...gross)+'%';
    });
    node('p',rule+t(' · 第一至第四周', ' · Weeks 1–4'),'hint');
    button(t('换个答案试试', 'Try another answer'),ask,'primary bottom');
    button(t('＋ 新任务', '+ New task'),()=>edit(true,''),'custom');
  }

  function customReceipt() {
    scene('ask');
    phase = 'custom';
    agent(t('示例预览', 'Preview'),goal,[t('已确认回答内容', 'Reply confirmed'),t('演示在这里结束', 'End of preview')],t('自定义回答只在本页预览，没有发送。', 'Preview only. Your reply stays here.'),'idle');
    header(t('你的回答', 'Your reply'));
    result(t('仅供预览', 'Preview only'),answer,true);
    node('p',t('网页不会调用 AI。选择预设答案，可以看到两种计算结果。', 'No AI is connected. Choose a preset answer to see how the report changes.'),'hint');
    button(t('返回选项', 'Back to choices'),ask,'primary bottom');
  }

  function edit(isNew, text) {
    if (isNew) {
      scene('idea');
      agent(t('等待输入', 'Ready'),t('销售分析', 'Sales'),[t('已选定项目', 'Project selected'),t('等待你的新任务', 'Waiting for a new task')],t('在小屏上写下想法，确认后才会发出。', 'Write an idea on Pebble, then confirm.'),'idle',t('新会话', 'New session'));
    }
    header(isNew ? t('新想法', 'New idea') : t('自己回答', 'Write a reply'));
    node('p',isNew ? t('给示例项目开一个新会话。', 'Start a session in Sales.') : question,'hint');
    const input = node('textarea','');
    input.value = text;
    input.maxLength = 120;
    input.placeholder = isNew ? t('想让 AI 做什么？', 'What should AI do?') : t('写下你的回答', 'Type your reply');
    input.setAttribute('aria-label',input.placeholder);
    input.oninput = () => input.setCustomValidity('');
    if (isNew) button(t('填入示例想法', 'Use an example'),()=>{
      input.value=t('把四周的销售趋势画成一张折线图。', 'Plot sales for all four weeks on a line chart.');
      input.setCustomValidity('');
    });
    const row = node('div','','row bottom');
    button(t('返回', 'Back'),isNew ? home : ask,'',row);
    button(t('检查内容', 'Review'),()=>{
      const draft = input.value.trim();
      if (draft) review(isNew,draft);
      else {
        input.setCustomValidity(isNew ? t('请先写一个想法。', 'Enter an idea first.') : t('请先写下回答。', 'Write a reply first.'));
        input.reportValidity();
      }
    },'primary',row);
  }

  function review(isNew, text) {
    header(isNew ? t('确认新建', 'Review new task') : t('确认回答', 'Review reply'));
    result(isNew ? t('项目', 'Project') : t('原问题', 'Question'),isNew ? t('销售分析', 'Sales') : question);
    result(t('将发送', 'Ready to send'),text,true);
    const row=node('div','','row bottom');
    button(t('修改', 'Edit'),()=>edit(isNew,text),'',row);
    button(isNew ? t('创建并开始', 'Start task') : t('发送回答', 'Send reply'),()=>{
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
    agent(t('已排队', 'Queued'),idea,[t('收到新任务', 'Task received'),t('新会话已创建', 'Session created'),t('等待执行', 'In the queue')],t('已在销售分析项目中创建会话。', 'New session in Sales.'),'in',t('新会话', 'New session'));
    header(t('新会话已创建', 'Session created'));
    result(t('销售分析 · 已排队', 'Sales · Queued'),idea,true);
    node('p',t('示例任务只在这里显示。', 'This sample task stays in the demo.'),'hint');
    button(t('查看任务列表', 'View tasks'),home,'primary bottom');
  }

  async function quiet() {
    scene('quiet');
    agent(t('已连接', 'Online'),t('仅同步数量和编号', 'Only counts and IDs are shared'),[t('两个会话工作中', 'Two sessions running'),t('一个会话等你回答', 'One session waiting')],t('只显示匿名状态，回电脑回答。', 'Anonymous alerts. Reply on your computer.'),'out',t('极简提醒', 'Alerts'));
    hand.hidden = true;
    notice.textContent = t('两个会话工作中，一个在等待回答。极简模式只显示匿名状态。', 'Two tasks running, one waiting. Alerts show anonymous status only.');
    try {
      await quietDisplay.show();
    } catch {
      if (current!=='quiet') return;
      header(t('暂时无法加载', 'Unable to load'));
      node('p',t('请检查网络后再试。', 'Check your connection and try again.'));
      button(t('重新加载', 'Retry'),quiet,'primary bottom');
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

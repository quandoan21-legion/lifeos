/* Run against a local Firefox launched with --remote-debugging-port 9222. */
const assert = require('assert');
const path = require('path');
const ws = new WebSocket('ws://127.0.0.1:9222/session');
let nextId = 1;
const pending = new Map();
const errors = [];
ws.onmessage = event => {
  const message = JSON.parse(event.data);
  if (message.type === 'event') {
    if (message.method === 'log.entryAdded' && message.params.level === 'error') errors.push(message.params.text);
    return;
  }
  const wait = pending.get(message.id);
  if (!wait) return;
  pending.delete(message.id);
  message.type === 'success' ? wait.resolve(message.result) : wait.reject(new Error(JSON.stringify(message)));
};
function command(method, params = {}) {
  const id = nextId++;
  return new Promise((resolve, reject) => {pending.set(id, {resolve, reject}); ws.send(JSON.stringify({id, method, params}));});
}
function connected() {return new Promise((resolve, reject) => {ws.onopen = resolve; ws.onerror = reject;});}
let context;
async function inspect(expression) {
  const result = await command('script.evaluate', {expression:`(async()=>JSON.stringify(await (async()=>{${expression}})()))()`, target:{context}, awaitPromise:true});
  return JSON.parse(result.result.value);
}
async function main() {
  await connected();
  await command('session.new', {capabilities:{alwaysMatch:{}}});
  await command('session.subscribe', {events:['log.entryAdded']});
  context = (await command('browsingContext.create', {type:'tab'})).context;
  await command('browsingContext.navigate', {context, url:'http://127.0.0.1:8765/', wait:'complete'});
  const initial = await inspect("return [document.querySelectorAll('.tab').length,document.querySelector('#input-set-count').textContent,document.querySelectorAll('.finding').length,document.querySelector('#guard-badge').textContent]");
  assert.deepStrictEqual(initial, [3,'21',6,'PASS']);
  assert.deepStrictEqual(await inspect("return [document.querySelector('#coverage-back').classList.contains('active'),document.querySelector('#coverage-list').textContent.includes('8 sets'),document.querySelector('#muscle-figure [data-view=back]').style.display]"),[true,true,'inline']);
  assert.equal(await inspect("return document.querySelector('[data-page=landing]').classList.contains('active')"),true);
  assert.equal(await inspect("return document.querySelectorAll('[data-nav]').length"),7);
  await inspect("document.querySelector('[data-nav=\"today\"]').click();return 1");
  assert.equal(await inspect("return document.querySelector('[data-page=\"today\"]').classList.contains('active')"),true);
  assert.deepStrictEqual(await inspect("return [document.querySelector('#today-week').children.length,document.querySelector('#today-state').textContent,document.querySelector('#today-done').textContent]"),[7,'REST DAY','2']);
  await inspect("document.querySelector('#today-open-gym').click();return 1");
  assert.equal(await inspect("return document.querySelector('[data-page=\"gym\"]').classList.contains('active')"),true);
  await inspect("document.querySelector('[data-nav=\"reading\"]').click();document.querySelector('#reading-log').click();return 1");
  assert.equal(await inspect("return document.querySelector('#reading-today').textContent"),'30');
  assert.deepStrictEqual(await inspect("return [document.querySelector('#reading-week').textContent,document.querySelector('#reading-activity').children.length]"),['100',35]);
  await inspect("document.querySelector('[data-nav=\"chess\"]').click();document.querySelectorAll('#opening-tabs button')[1].click();return 1");
  assert.deepStrictEqual(await inspect("return [document.querySelectorAll('#chess-board .square').length,document.querySelector('#chess-moves').textContent.includes('d4')]"),[64,true]);
  assert.equal(await inspect("return document.querySelector('#chess-activity').children.length"),35);
  await inspect("document.querySelector('[data-nav=\"knowledge\"]').click();document.querySelectorAll('#knowledge-list button')[1].click();return 1");
  assert.equal(await inspect("return document.querySelector('#knowledge-title').textContent"),'Rest interval');
  await inspect("document.querySelectorAll('#knowledge-buckets button')[0].click();return 1");
  assert.equal(await inspect("return document.querySelectorAll('#knowledge-list button').length"),1);
  await inspect("document.querySelector('[data-nav=\"configure\"]').click();document.querySelector('[data-accent=\"blue\"]').click();return 1");
  assert.equal(await inspect("return document.documentElement.style.getPropertyValue('--lime')"),'#87c8ff');
  await inspect("document.querySelector('[data-config=\"plans\"]').click();return 1");
  assert.match(await inspect("return document.querySelector('#config-preview-text').textContent"),/five-day sample/);
  await inspect("document.querySelector('[data-nav=\"gym\"]').click();return 1");
  await inspect("document.querySelectorAll('.tab')[1].click();await new Promise(r=>setTimeout(r,250));return 1");
  const missed = await inspect("return [document.querySelector('#input-set-count').textContent,document.querySelector('.finding .state').textContent]");
  assert.deepStrictEqual(missed, ['2','cần theo dõi']);
  await inspect("document.querySelectorAll('.tab')[0].click();await new Promise(r=>setTimeout(r,250));document.querySelectorAll('.skip-toggle input')[1].click();await new Promise(r=>setTimeout(r,250));return 1");
  assert.equal(await inspect("return document.querySelector('#input-set-count').textContent"),'25');
  await inspect("const prior=document.querySelector('.prior');prior.open=true;const input=prior.querySelectorAll('input')[4];input.value='18';input.dispatchEvent(new Event('input',{bubbles:true}));await new Promise(r=>setTimeout(r,400));return 1");
  assert.match(await inspect("return document.querySelectorAll('.finding')[3].querySelector('p').textContent"),/2 higher reps, 2 lower reps/);
  await inspect("const select=document.querySelector('.set-row select');select.value='very_start';select.dispatchEvent(new Event('change',{bubbles:true}));await new Promise(r=>setTimeout(r,250));return 1");
  assert.equal(await inspect("return document.querySelectorAll('.finding .state')[2].textContent"),'cần theo dõi');
  await command('browsingContext.navigate', {context, url:'file://' + path.join(__dirname,'..','dist','lifevault-showcase.html'), wait:'complete'});
  const offline = await inspect("return [document.querySelectorAll('.tab').length,document.querySelector('#input-set-count').textContent,document.querySelectorAll('.finding').length]");
  assert.deepStrictEqual(offline,[3,'21',6]);
  assert.deepStrictEqual(errors,[]);
  console.log('Browser smoke: six vault tabs, module controls, gym edits, offline file, no console errors');
  await command('session.end');
  ws.close();
}
main().catch(error => {console.error(error);ws.close();process.exitCode=1;});

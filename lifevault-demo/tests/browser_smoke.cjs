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
  console.log('Browser smoke: hosted tabs, skip, fatigue edit, six findings, offline file, no console errors');
  await command('session.end');
  ws.close();
}
main().catch(error => {console.error(error);ws.close();process.exitCode=1;});

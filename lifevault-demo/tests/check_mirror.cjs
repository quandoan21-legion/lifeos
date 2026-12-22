const fs = require('fs');
const vm = require('vm');
const assert = require('assert');
const path = require('path');
const root = path.join(__dirname, '..');
const code = fs.readFileSync(path.join(root, 'app.js'), 'utf8');
const context = vm.createContext({document:{querySelector:()=>({})},location:{protocol:'file:'},console});
vm.runInContext(code.slice(0, code.indexOf("$('#completed-week').oninput")), context);
function result(data){context.sample=data;return vm.runInContext('offlineEvaluate(sample)',context)}
for(const [name,sets,feedback,volume,states] of [
  ['back',21,20,8751,['có bằng chứng','có bằng chứng','có bằng chứng','cần theo dõi','có bằng chứng','cần theo dõi']],
  ['missed-week',2,2,774,['cần theo dõi','cần theo dõi','cần theo dõi','cần theo dõi','có bằng chứng','cần theo dõi']],
  ['missing',3,0,360,['thiếu dữ liệu','thiếu dữ liệu','thiếu dữ liệu','thiếu dữ liệu','cần theo dõi','cần theo dõi']]
]){
  const data=JSON.parse(fs.readFileSync(path.join(root,'demo_data',name+'.json')));
  const actual=result(data);
  assert.deepStrictEqual([actual.metrics.logged_sets,actual.metrics.feedback_sets,actual.metrics.volume_kg_reps],[sets,feedback,volume]);
  assert.deepStrictEqual(Array.from(actual.findings,x=>x.state),states);
}
const edited=JSON.parse(fs.readFileSync(path.join(root,'demo_data/back.json')));
edited.exercises[1].skipped=false;
assert.equal(result(edited).metrics.logged_sets,25);
console.log('Offline mirror: 3 fixtures and skip edit match Python expectations');

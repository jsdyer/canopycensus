import test from 'node:test';
import assert from 'node:assert/strict';
import {search, options} from '../web/model.mjs';
const data = {areas:['Est','Ouest'],streets:['Duclos','Elm'],species:[['Maple','Acer','Érable'],['Oak','Quercus','Chêne']],rows:[[0,0,0,7,2,1995,2000],[0,1,1,3,0,null,null],[1,1,0,5,0,null,null]]};
test('arbitrary accented species uses the selected area denominator and preserves missing years',()=>{
  assert.deepEqual(options(data),['Est','Ouest']);
  const report=search(data,'erable','Est');
  assert.match(report.summary,/70.0% of 10/);
  assert.equal(report.cells[0][4],'1995–2000 (2 dated)');
  assert.equal(search(data,'Quercus','').cells[0][4],'Unreported');
  assert.equal(search(data,'missing','').cells.length,0);
});

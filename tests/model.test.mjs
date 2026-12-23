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

test('Edmonton flags use the full neighbourhood denominator and preserve unknowns', () => {
  const data = {areas:['West'],streets:['Park'],species:[['Apple','Malus','']],
    fruits:[['yes','Apple'],['no',''],['unknown','']],
    rows:[[0,0,0,3,1,2001,2001,0],[0,0,0,5,0,null,null,1],[0,0,0,2,0,null,null,2]]};
  const match = search(data, 'apple', 'West', 'yes');
  assert.match(match.summary, /30.0% of 10/);
  assert.match(match.summary, /1 matching records have a reported planting date/);
  assert.equal(match.cells[0].at(-1),'Yes · Apple');
  assert.equal(search(data,'','West','unknown').cells[0].at(-1),'Unreported');
});

test('exact genus excludes similarly named other trees and retains the French names',()=>{
  const data={areas:['X'],streets:['Acer Street'],species:[['Maple','Acer saccharum','Érable à sucre'],['Plane','Platanus x acerifolia','Platane de Londres']],
    rows:[[0,0,0,7,2,1995,2000],[0,0,1,15,0,null,null]]};
  const fr=search(data,'','X','','','Acer','fr-CA');
  assert.equal(fr.total,7);
  assert.equal(fr.base,22);
  assert.equal(fr.dated,2);
  assert.equal(fr.cells[0][1],'Érable à sucre');
  assert.equal(search(data,'Acer','X').total,22);
  assert.equal(search(data,'acer','X','','','Acer').total,7);
});

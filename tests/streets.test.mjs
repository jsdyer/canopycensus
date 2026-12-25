import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {streetCounts, compareStreets} from '../web/streets.mjs';
import {search} from '../web/model.mjs';

const fixture = {
  areas:['West','East'],
  streets:['Oak St','Oak St Extension','Maple St','North Rd'],
  species:[['Maple','Acer rubrum',''],['Plane','Platanus x acerifolia',''],['Stump','Stump','']],
  rows:[[0,0,0,20,0],[1,0,0,10,0],[1,0,1,67,0],[1,0,2,3,0],[0,1,0,50,0],[1,2,0,12,0],[1,2,1,8,0],[0,3,1,19,0]]
};

test('whole street and genus across areas, including unknowns in the denominator',()=>{
  const groups=streetCounts(fixture,'Acer');
  assert.deepEqual(groups.get('Oak St'),{label:'Oak St',count:30,total:100});
  assert.equal(groups.get('North Rd').count,0);
  const match=search(fixture,'','','','','Acer','en-CA','Oak St');
  assert.equal(match.total,30);
  assert.equal(match.base,100);
  assert.equal(match.cells.length,2);
  assert.match(match.summary,/30.0% of 100 records in Oak St/);
  assert.equal(search(fixture,'','West','','','Acer','en-CA','Oak St').base,20);
});

test('switching scales reverses the leader and preserves valid zeros and ties',()=>{
  const groups=streetCounts(fixture,'Acer');
  const pair=[groups.get('Oak St'),groups.get('Maple St')];
  assert.equal(compareStreets(...pair,false).winner,'Oak St');
  assert.deepEqual(compareStreets(...pair,false).values.map(item=>item.width),[100,40]);
  assert.equal(compareStreets(...pair,true).winner,'Maple St');
  assert.deepEqual(compareStreets(...pair,true).values.map(item=>item.width),[30,60]);
  const empty=streetCounts(fixture,'Pinus');
  const tie=compareStreets(empty.get('Oak St'),empty.get('North Rd'),false);
  assert.deepEqual(tie.values.map(item=>item.width),[0,0]);
  assert.equal(tie.winner,'');
});

test('every preset reconciles with the current Vancouver search and grouped source',()=>{
  const read=path=>JSON.parse(readFileSync(new URL(path,import.meta.url),'utf8'));
  const city=read('../web/data/vancouver.json');
  const {pairs}=read('../config/streets.json');
  for (const [a,b,g] of pairs) {
    const groups=streetCounts(city,g);
    for (const street of [a,b]) {
      const exact=search(city,'','','','',g,'en-CA',street);
      assert.equal(exact.total,groups.get(street).count);
      assert.equal(exact.base,groups.get(street).total);
      assert.ok(exact.base>0);
    }
  }
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {acceptedNames,statusLink,incoming} from '../web/species.mjs';
import {search} from '../web/model.mjs';

test('Only unique accepted binomials can carry a tree to Plant Atlas',()=>{
  const names=acceptedNames({1:'Acer rubrum',2:'Acer negundo',3:'Acer negundo',4:'Acer rubrum var. rubrum'});
  assert.equal(statusLink(names,'halifax','Acer rubrum'),'/plantatlas/?taxon=1&species=Acer+rubrum&province=NS#native');
  for (const n of ['Acer negundo','Acer rubrum var. rubrum','maple','']) assert.equal(statusLink(names,'halifax',n),null);
  assert.equal(statusLink(names,'unknown','Acer rubrum'),null);
});
test('The selection cannot broaden to a cultivar or transfer a private query',()=>{
  const parse=s=>incoming(new URLSearchParams(s),{halifax:{}});
  const url='city=halifax&species=Acer+rubrum';
  assert.deepEqual(parse(url+'&q=private'),{city:'halifax',name:'Acer rubrum'});
  assert.equal(parse(url+'&city=halifax').invalid,true);
  assert.equal(parse('species=Acer+rubrum').invalid,true);
  const data={areas:['Test'],streets:['Street'],species:[['Red','Acer rubrum'],['Red','Acer rubrum var. rubrum']],
    rows:[[0,0,0,2,0],[0,0,1,4,0]]};
  assert.deepEqual(search(data,'','','','Acer rubrum').botanical,['Acer rubrum']);
  assert.equal(search(data,'rubrum','').cells.length,2);
});

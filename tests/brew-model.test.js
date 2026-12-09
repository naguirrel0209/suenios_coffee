import test from 'node:test';
import assert from 'node:assert/strict';
import {methods,calculateRecipe,brewFrame} from '../src/lib/brew-model.js';

test('filter and immersion calculate water while espresso calculates beverage yield',()=>{
  assert.deepEqual(calculateRecipe('v60',30),{dose:30,output:480,espresso:false});
  assert.deepEqual(calculateRecipe('french',30),{dose:30,output:480,espresso:false});
  assert.deepEqual(calculateRecipe('espresso',18),{dose:18,output:36,espresso:true});
  assert.equal(calculateRecipe('v60','12.5').output,200);
});
test('invalid and empty doses produce no misleading recipe',()=>{
  for(const input of ['', ' ',0,-10,101,'abc',Infinity,NaN])assert.equal(calculateRecipe('v60',input),null);
  assert.equal(calculateRecipe('unknown',20),null);
  assert.equal(calculateRecipe('v60',100).output,1600);
});
test('all method timelines stay finite and hold their boundaries',()=>{
  for(const method of Object.keys(methods)){
    assert.deepEqual(brewFrame(method,-1),brewFrame(method,0));
    assert.deepEqual(brewFrame(method,2),brewFrame(method,1));
    assert.equal(methods[method].steps.length,4);
    for(let i=0;i<=500;i++)for(const part of Object.values(brewFrame(method,i/500))){
      if('opacity'in part)assert.ok(part.opacity>=0&&part.opacity<=1);
      if('transform'in part)assert.doesNotMatch(part.transform,/NaN|Infinity/);
    }
  }
});
test('pressing happens after steeping and espresso extraction follows tamping',()=>{
  assert.equal(brewFrame('french',.5).plunger.transform,'translate(0px, 0px)');
  assert.equal(brewFrame('french',1).plunger.transform,'translate(0px, 118px)');
  assert.equal(brewFrame('french',.6).kettle.opacity,0);
  assert.equal(brewFrame('french',.6).stream.opacity,0);
  assert.equal(brewFrame('espresso',.3).stream.opacity,0);
  assert.ok(brewFrame('espresso',.65).stream.opacity>.9);
  assert.equal(brewFrame('espresso',1).stream.opacity,0);
  assert.equal(brewFrame('espresso',1).coffee.opacity,1);
  assert.equal(brewFrame('v60',1).coffee.opacity,1);
  assert.equal(brewFrame('v60',1).kettle.opacity,0);
});

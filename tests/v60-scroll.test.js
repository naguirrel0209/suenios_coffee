import test from 'node:test';
import assert from 'node:assert/strict';
import {ritualProgress, ritualFrame, ritualStep, ritualTextMotion, createRitualSeeker} from '../src/lib/v60-scroll.js';

test('desktop text moves continuously with scroll and fades at the viewport edges', () => {
  const a=ritualTextMotion(.25,1,900,808,190);
  const b=ritualTextMotion(.25+100/2880,1,900,808,190);
  assert.equal(a.y,-95);assert.equal(a.opacity,1);
  assert.ok(Math.abs(b.y-a.y+100)<.0001);
  assert.equal(ritualTextMotion(0,3,900,808,190).opacity,0);
  const previous=ritualTextMotion(.125,0,900,808,190),next=ritualTextMotion(.125,1,900,808,190);
  assert.ok(previous.y<0 && next.y>0);
  assert.ok(previous.opacity>0 && previous.opacity<1 && next.opacity>0 && next.opacity<1);
});

test('V60 scroll maps to the four exact exported frame ranges and reverses', () => {
  assert.equal(ritualProgress(92,92,4000,808),0);
  assert.equal(ritualProgress(92-3192,92,4000,808),1);
  assert.equal(ritualProgress(200,92,4000,808),0);
  assert.equal(ritualFrame(1),383);
  for (const [frame,step] of [[0,0],[95,0],[96,1],[191,1],[192,2],[287,2],[288,3],[383,3]]) {
    assert.equal(ritualStep(frame/383),step);
  }
  const forward=Array.from({length:384},(_,frame)=>ritualFrame(frame/383));
  assert.deepEqual([...forward].reverse(),Array.from({length:384},(_,i)=>ritualFrame((383-i)/383)));
});

test('V60 decoder queues the latest destination through loading and in-flight seeks', () => {
  const listeners=new Map(), seeks=[];
  let time=0;
  const video={readyState:0,duration:NaN,seeking:false,pause(){},
    addEventListener(name,fn){listeners.set(name,fn);},removeEventListener(name){listeners.delete(name);},
    get currentTime(){return time;},set currentTime(value){time=value;seeks.push(value);this.seeking=true;}};
  const controller=createRitualSeeker(video);
  controller.seek(.5);assert.equal(seeks.length,0);
  video.readyState=2;video.duration=16;listeners.get('loadedmetadata')();
  assert.equal(seeks.at(-1),192/24);
  controller.seek(1);controller.seek(.25);assert.equal(seeks.length,1);
  video.seeking=false;listeners.get('seeked')();assert.equal(seeks.at(-1),96/24);
  video.seeking=false;controller.seek(0);assert.equal(seeks.at(-1),0);
  video.seeking=false;controller.seek(1);assert.equal(seeks.at(-1),383/24);
  controller.dispose();assert.equal(listeners.size,0);
  video.seeking=false;controller.seek(0);assert.equal(seeks.at(-1),383/24);
});

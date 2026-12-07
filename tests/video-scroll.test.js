import test from 'node:test';
import assert from 'node:assert/strict';
import {sectionProgress, videoTime, createScrollSeeker} from '../src/video-scroll.js';

test('sticky travel starts at the pin, reverses, and releases at the last frame', () => {
  assert.equal(sectionProgress(800, 112, 2548, 748), 0);
  assert.equal(sectionProgress(112, 112, 2548, 748), 0);
  assert.equal(sectionProgress(-788, 112, 2548, 748), .5);
  assert.equal(sectionProgress(-1688, 112, 2548, 748), 1);
  assert.equal(sectionProgress(-2200, 112, 2548, 748), 1);
  assert.equal(sectionProgress(-338, 112, 2548, 748), .25);
});

test('8-second preview seeks frame 0 through 191 without reaching the empty end', () => {
  assert.equal(videoTime(0, 8), 0);
  assert.equal(videoTime(1, 8), 191 / 24);
  assert.equal(videoTime(2, 8), 191 / 24);
  assert.equal(videoTime(-1, 8), 0);
  for (const duration of [NaN, Infinity, 0]) assert.equal(videoTime(.5, duration), 0);
});

test('a scroll burst queues only the newest seek and supports reverse without playback', () => {
  const events = new EventTarget();
  let currentTime = 0, seeking = false, writes = [], pauses = 0;
  const video = {
    duration: 8, readyState: 1,
    get currentTime() {return currentTime;},
    set currentTime(value) {currentTime = value; seeking = true; writes.push(value);},
    get seeking() {return seeking;},
    pause() {pauses++;},
    addEventListener: (...args) => events.addEventListener(...args),
    removeEventListener: (...args) => events.removeEventListener(...args),
  };
  const finish = () => {seeking = false; events.dispatchEvent(new Event('seeked'));};
  const seeker = createScrollSeeker(video);
  seeker.seek(.3); seeker.seek(.8); seeker.seek(.6);
  assert.equal(writes.length, 1);
  finish();
  assert.deepEqual(writes, [videoTime(.3, 8), videoTime(.6, 8)]);
  finish();
  assert.equal(writes.length, 2);
  seeker.seek(.2); finish();
  assert.equal(currentTime, videoTime(.2, 8));
  assert.equal(writes.length, 3);
  events.dispatchEvent(new Event('play'));
  assert.equal(pauses, 2);
  seeker.dispose();
  events.dispatchEvent(new Event('seeked'));
  assert.equal(writes.length, 3);
  assert.equal(pauses, 3);
});

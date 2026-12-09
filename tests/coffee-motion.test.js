import test from 'node:test';
import assert from 'node:assert/strict';
import {journeyFrame, particleFrame} from '../src/lib/coffee-motion.js';

test('scroll boundaries hold the first and last scene', () => {
  assert.deepEqual(journeyFrame(-2), journeyFrame(0));
  assert.deepEqual(journeyFrame(3), journeyFrame(1));
  assert.equal(journeyFrame(0).bean.opacity, 1);
  assert.equal(journeyFrame(0).cup.opacity, 0);
  assert.equal(journeyFrame(1).bean.opacity, 0);
  assert.equal(journeyFrame(1).dripper.opacity, 0);
  assert.equal(journeyFrame(1).cup.opacity, 1);
  assert.equal(journeyFrame(1).coffee.opacity, 1);
});

test('extraction connects the opening bean to a filled cup without an empty scene', () => {
  for (let step = 0; step <= 1000; step++) {
    const scene = journeyFrame(step / 1000);
    assert.ok(Math.max(scene.bean.opacity, scene.dripper.opacity, scene.cup.opacity) >= .35);
    for (const part of Object.values(scene)) {
      if ('opacity' in part) assert.ok(part.opacity >= 0 && part.opacity <= 1);
      if ('transform' in part) assert.doesNotMatch(part.transform, /NaN|Infinity/);
    }
  }
  assert.ok(journeyFrame(.6).stream.opacity > .9);
});

test('particles emerge only during the opening and disappear before the final cup', () => {
  for (let i = 0; i < 28; i++) {
    assert.equal(particleFrame(0, i).opacity, 0);
    assert.equal(particleFrame(1, i).opacity, 0);
    assert.ok(particleFrame(.35, i).opacity >= 0 && particleFrame(.35, i).opacity <= 1);
  }
  assert.ok(Array.from({length:28}, (_, i) => particleFrame(.35, i).opacity).some(v => v > .8));
});

test('mobile narrows the bean opening while preserving the same narrative timing', () => {
  const desktop = journeyFrame(.34);
  const mobile = journeyFrame(.34, true);
  assert.notEqual(desktop.left.transform, mobile.left.transform);
  assert.equal(desktop.dripper.opacity, mobile.dripper.opacity);
  assert.deepEqual(journeyFrame(1, true).cup, journeyFrame(1).cup);
});

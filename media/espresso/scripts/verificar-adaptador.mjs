import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {frameForProgress, stepForProgress, timeForProgress, createEspressoSequence, createEspressoVideoSeeker} from '../web/espresso-sequence.js';

for (const [p, frame] of [[-1,1],[0,1],[.25,145],[.5,289],[.75,432],[1,576],[2,576],[NaN,1]]) {
  assert.equal(frameForProgress(p),frame);
  assert.equal(stepForProgress(p),Math.floor((frame-1)/144));
  assert.equal(timeForProgress(p),(frame-1)/24);
}
const listeners=new Map();
const video={readyState:0,seeking:false,duration:NaN,currentTime:0,pause(){},addEventListener(e,fn){listeners.set(e,fn)},removeEventListener(e){listeners.delete(e)}};
const seeker=createEspressoVideoSeeker(video);
seeker.seek(1);assert.equal(video.currentTime,0);
video.readyState=1;video.duration=24;listeners.get('loadedmetadata')();assert.equal(video.currentTime,575/24);
video.seeking=true;seeker.seek(0);assert.equal(video.currentTime,575/24);
video.seeking=false;listeners.get('seeked')();assert.equal(video.currentTime,0);
seeker.dispose();assert.equal(listeners.size,0);

const pending=[],drawn=[];
globalThis.Image=class {set src(value){this.url=value;pending.push(this)}};
const canvas={getContext(){return {drawImage(image){drawn.push(image.url)}}}};
const sequence=createEspressoSequence(canvas,'/web/');
sequence.seek(0);sequence.seek(1);assert.equal(pending.length,1);
pending[0].onload();assert.equal(drawn.length,0);assert.equal(pending.length,2);
pending[1].onload();assert.deepEqual(drawn,['/web/frames/espresso-0576.webp']);
sequence.seek(0);sequence.seek(.5);pending[2].onload();pending[3].onload();
assert.equal(drawn.at(-1),'/web/frames/espresso-0289.webp');
sequence.still();sequence.dispose();pending[4].onload();assert.equal(drawn.length,2);

const result={passed:true,checks:['progress bounds','step/frame mapping','metadata readiness','queued video seek','reverse video seek','listener cleanup','latest image wins','reverse image sequence','dispose during image load']};
writeFileSync(new URL('../reports/verificacion-adaptador.json',import.meta.url),JSON.stringify(result,null,2));
console.log(JSON.stringify(result));

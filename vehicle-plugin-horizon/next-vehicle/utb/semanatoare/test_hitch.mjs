import assert from 'node:assert/strict';import {hitchPose,PIVOT_Y,PIVOT_Z,EYE_Y,EYE_Z,FORWARD,DELTA_Y} from './hitch.mjs';
for(const ground of [-.5,0,.5])for(const h of [ground+EYE_Y-1,ground+EYE_Y,ground+EYE_Y+1]){
 const p=hitchPose(h,ground);assert.ok(p);
 const actualY=p.pivotY+FORWARD*Math.sin(p.pitch)+DELTA_Y*Math.cos(p.pitch);
 const actualForward=FORWARD*Math.cos(p.pitch)-DELTA_Y*Math.sin(p.pitch);
 assert.ok(Math.abs(actualY-h)<1e-10);assert.ok(Math.abs(actualForward-p.forward)<1e-10);
 assert.ok(Math.abs(FORWARD-(PIVOT_Z-EYE_Z))<1e-10);
}
assert.equal(hitchPose(10),null);assert.equal(hitchPose(NaN),null);
console.log('PASS: articulated drawbar reaches the pin at -1, 0, +1 blocks; unreachable heights rejected.');

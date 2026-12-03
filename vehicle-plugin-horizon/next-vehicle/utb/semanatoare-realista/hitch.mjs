/** Articulated drawbar preview. The chassis stays level; its front pivot and
 * the tractor pin are joined by a fixed-length bar. This is geometry only:
 * the game must still resolve collisions and impossible couplings safely. */
export const PIVOT_Y=6.5/16, PIVOT_Z=-4/16, EYE_Y=6.5/16, EYE_Z=-22.6/16;
export const FORWARD=PIVOT_Z-EYE_Z, DELTA_Y=EYE_Y-PIVOT_Y;
export function hitchPose(hitchY,groundY=0){
 const dy=hitchY-groundY-PIVOT_Y,length=Math.hypot(FORWARD,DELTA_Y);
 if(!Number.isFinite(dy)||Math.abs(dy)>length)return null;
 const pitch=Math.asin(dy/length)-Math.atan2(DELTA_Y,FORWARD);
 return {pitch,forward:FORWARD*Math.cos(pitch)-DELTA_Y*Math.sin(pitch),pivotY:groundY+PIVOT_Y};
}

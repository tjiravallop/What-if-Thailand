// Keep body yaw local. Screen-space gaze and blink cues come from the shot.
module.exports=function split(body,actor,startFrame,gazeTarget,blink=[]){
 if(!actor||!Number.isInteger(startFrame)||startFrame<0||!Array.isArray(gazeTarget)||gazeTarget.length!==2||
    !gazeTarget.every(v=>Number.isFinite(v)&&Math.abs(v)<=1))throw Error('Shot gaze required')
 const {emotion,intensity,actingStyle,onsetFrames,holdFrames,releaseFrames}=body
 return {actor,startFrame,body,expression:{emotion,intensity,actingStyle,onsetFrames,holdFrames,releaseFrames,gazeTarget,blink}}
}

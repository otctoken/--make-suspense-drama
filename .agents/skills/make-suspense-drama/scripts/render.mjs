// From project root: node path/to/render.mjs shot.mjs output.mp4
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {existsSync} from 'node:fs';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
const [file,out]=process.argv.slice(2);
if(!file||!out?.endsWith('.mp4')||existsSync(out))throw Error("Supply a shot module and a new .mp4 path");
const req=createRequire(resolve('package.json'));
const {createCanvas,loadImage}=req('@napi-rs/canvas');
const shot=await import(pathToFileURL(resolve(file)).href);
const {width:w,height:h,fps,frames,start=0,audio,draw}=shot;
if(![w,h,fps,frames].every(x=>Number.isInteger(x)&&x>0)||w%2||h%2||!Number.isInteger(start)||start<0||typeof draw!=='function')throw Error('Bad shot spec');
const canvas=createCanvas(w,h),ctx=canvas.getContext('2d');
const images={};
for(const [id,p] of Object.entries(shot.images??{})){
  if(!existsSync(p))throw Error('Missing local image '+p);
  images[id]=await loadImage(resolve(p));
}
const args=['-v','error','-n','-f','rawvideo','-pixel_format','rgba','-video_size',w+'x'+h,'-framerate',String(fps),'-i','pipe:0'];
if(audio)args.push('-ss',String(start/fps),'-i',resolve(audio),'-af','apad','-c:a','aac','-ar','48000','-b:a','192k');
args.push('-t',String(frames/fps),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',out);
const proc=spawn('ffmpeg',args,{stdio:['pipe','inherit','inherit']});
let failure;
const done=new Promise(ok=>{proc.once('error',err=>{failure=err;ok(-1)});proc.once('close',ok)});
proc.stdin.on('error',e=>{failure=e});
try{
  for(let f=0;f<frames;f++){
    ctx.save();
    ctx.fillStyle='#000';
    ctx.fillRect(0,0,w,h);
    await draw(ctx,{f,g:start+f,t:f/fps,fps,w,h,images});
    ctx.restore();
    if(failure||proc.stdin.destroyed)throw failure??Error('FFmpeg exited');
    if(!proc.stdin.write(Buffer.from(ctx.getImageData(0,0,w,h).data)))await once(proc.stdin,'drain');
  }
  proc.stdin.end();
  const code=await done;
  if(failure||code!==0)throw failure??Error('FFmpeg exit '+code);
  console.log(out,frames,'frames at',fps,'fps');
}catch(e){
  proc.kill();
  await done;
  throw e;
}

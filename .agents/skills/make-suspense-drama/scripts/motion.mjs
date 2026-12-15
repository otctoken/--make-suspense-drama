// Absolute frames. Positions in the same local space; angles in radians.
const clip=(x,a,b)=>Math.max(a,Math.min(x,b));
export function ease(f,start,end){
  if(!(end>start)) throw Error("end must exceed start");
  const t=clip((f-start)/(end-start),0,1);
  return t*t*t*(10-15*t+6*t*t);
}
// Keys [frame,value,velocity per frame]. At a hold set velocity to 0.
// For a through-pose supply the same nonzero derivative from either side.
export function track(f,keys){
  if(!keys.length || keys.some(([t,v,s=0],i)=>![t,v,s].every(Number.isFinite)||(i&&keys[i-1][0]>=t))) throw Error("invalid track");
  if(f<=keys[0][0])return keys[0][1];
  for(let i=1;i<keys.length;i++){
    const [b,y,v=0]=keys[i], [a,x,u=0]=keys[i-1];
    if(f<=b){
      const h=b-a,t=(f-a)/h;
      return x+(y-x)*t*t*(3-2*t)+h*t*(1-t)*((1-t)*u-t*v);
    }
  }
  return keys[keys.length-1][1];
}
export function reach([x,y],[tx,ty],upper,lower,side=1){
  if(!(upper>0&&lower>0&&Math.abs(side)===1))throw Error("bad rig");
  const dx=tx-x,dy=ty-y,r=Math.hypot(dx,dy);
  const d=clip(r,Math.max(1e-7,Math.abs(upper-lower)),upper+lower);
  const a=Math.atan2(dy,dx);
  const b=a+side*Math.acos(clip((upper**2+d*d-lower**2)/(2*upper*d),-1,1));
  const elbow=[x+upper*Math.cos(b),y+upper*Math.sin(b)];
  const hand=[x+d*Math.cos(a),y+d*Math.sin(a)];
  return {elbow, hand, error:Math.abs(d-r), upperAngle:b,
    lowerAngle:Math.atan2(hand[1]-elbow[1],hand[0]-elbow[0])};
}
// Map a local point (e.g. flashlight lens) through a pinned grip.
export function pin([hx,hy],[gx,gy],angle,[px,py],scale=1){
  const c=Math.cos(angle)*scale,s=Math.sin(angle)*scale;
  return [hx+c*(px-gx)-s*(py-gy),hy+s*(px-gx)+c*(py-gy)];
}

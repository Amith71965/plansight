const ctx = document.getElementById("drawing").getContext("2d");
const mix = (a,b,k) => a+(b-a)*k;
function cue(t, start, end) {
  const x = Math.max(0, Math.min(1, (t-start)/(end-start)));
  return x*x*(3-2*x);
}
function glow(c, x, y, radius, color) {
  const g = c.createRadialGradient(x,y,0,x,y,radius);
  g.addColorStop(0,color);
  g.addColorStop(1,"transparent");
  c.fillStyle = g;
  c.fillRect(x-radius,y-radius,radius*2,radius*2);
}

function grid(c, x, y, w, h) {
  c.fillStyle = "#0c2131";
  c.fillRect(x,y,w,h);
  for (let i=0; i<=W; i+=50)
    line(c,[[i,0],[i,H]], i%250 ? "#152e40" : "#1b394c", 1.2);
  for (let i=0; i<=H; i+=50)
    line(c,[[0,i],[W,i]], i%250 ? "#152e40" : "#1b394c", 1.2);
}

function energize(c, t) {
  circuits.forEach((wire,i) => {
    const pulse = cue(t, i===2 ? 0 : 0.84+i*.12, i===2 ? 1.56 : 1.72+i*.12);
    if (pulse===0) return;
    const head = Math.round(pulse*(wire.length-1));
    const [x,y] = wire[head];
    line(c, wire.slice(0,head+1), brass, 3);
    if (pulse<1) {
      glow(c,x,y,78,"#ff982aad");
      glow(c,x,y,12,"#ffffff");
    }
    for (const end of [0,wire.length-1]) {
      if (head < end) continue;
      const [px,py] = wire[end];
      glow(c,px,py,108,"#ff992756");
      lamp(c,px,py,brass,4);
    }
  });
}

// Orthographic camera. Each tile is its own plane with a world-space elevation.
function plate(c, bounds, index, t, tilt, wide, settle) {
  const [x,y,r,b] = bounds, w = r-x, h = b-y;
  const lift = cue(t,4.05+index*.49,4.95+index*.49);
  if (!lift) return;
  const amount = lift * (1-settle);
  const dx = (W/2 + (index%3-1)*1120 - x - w/2)*amount;
  const dy = (index<3?-1:1)*345*amount;
  const z = (190+index*51)*amount;
  const hue = [aqua,brass,"#98c9ff"][index%3];
  c.save();
  c.translate(dx,dy);
  c.fillStyle = "rgba(0,5,12," + .55*amount + ")";
  c.fillRect(x+20,y+30,w,h);
  c.translate(0,-z*Math.tan(tilt));
  c.globalAlpha = lift;
  if (amount>0) {
    c.globalAlpha = amount;
    c.fillStyle = "#406578";
    c.fillRect(x,b,w,16*amount);
    c.fillStyle = "#102d40";
    c.fillRect(x,y,w,h);
    c.drawImage(sheet,2*x,2*y,2*w,2*h,x,y,w,h);
    c.globalAlpha = lift;
  }
  const gleam = c.createLinearGradient(x,y,r,b);
  gleam.addColorStop(0,hue+"42");
  gleam.addColorStop(.48,hue+"0a");
  gleam.addColorStop(1,hue+"24");
  c.fillStyle = gleam;
  c.fillRect(x,y,w,h);
  c.strokeStyle = hue;
  c.lineWidth = (5+4*amount)/wide;
  c.strokeRect(x+4,y+4,w-8,h-8);
  const tagX = x + (index%3===0 ? 38 : index%3===1 ? 190 : 503);
  const tagY = y + (index<3?48:835);
  c.fillStyle = hue;
  c.fillRect(tagX,tagY,142,92);
  type(c, String(index+1).padStart(2,"0"), tagX+71, tagY+69, 66,"#061320","center");
  c.restore();
}

function subtitle(t, start, finish, eyebrow, first, second, info) {
  const fade = cue(t,start,start+.5)*(1-cue(t,finish-.44,finish));
  if (!fade) return;
  ctx.save();
  ctx.globalAlpha = fade;
  ctx.translate(166, (start<1 ? 664 : 388) + (1-fade)*30);
  ctx.letterSpacing = "3px";
  type(ctx,eyebrow,0,0,22,brass);
  ctx.letterSpacing = "-4px";
  type(ctx,first,-4,112,94,frost,"left","Arial");
  type(ctx,second,-4,204,94,aqua,"left","Arial");
  ctx.letterSpacing = "0px";
  if (info) type(ctx,info,1,281,26,"#c0d9e5");
  ctx.restore();
}

function drawFrame(t) {
  const c = ctx;
  const pull = cue(t,1.78,4.26), open = cue(t,3.7,7.2), settle = cue(t,8.35,10.7);
  const tilt = mix(.74,.09,pull) + .59*open - .68*settle;
  const angle = mix(-.26,.09,pull) - .22*open + .13*settle;
  const scale = mix(3.72-.29*Math.min(t,2.5),.424,pull)-.126*open+.126*settle+.008*cue(t,10.7,14.6);
  c.fillStyle = "#04111d";
  c.fillRect(0,0,1920,1080);
  glow(c,1240,540,1040,"#16415c");
  for (let x=0;x<=1920;x+=48) for (let y=0;y<=1080;y+=48) {
    c.fillStyle = "#86cdff28";
    c.fillRect(x+12,y+14,2,2);
  }
  c.save();
  const origin = mix(1130,1280,pull);
  c.translate(origin, mix(435,540,pull)+81*(open-settle));
  c.rotate(angle);
  c.scale(scale,scale*Math.cos(tilt));
  c.translate(-mix(1040+155*cue(t,-.6,2.7), W/2,pull),-mix(355,H/2,pull));
  c.fillStyle = "#000709a8";
  c.fillRect(-6,18,W+12,H+58);
  c.fillStyle = "#58707d";
  c.fillRect(0,0,W,H+24*Math.sin(tilt));
  grid(c,0,0,W,H);
  glow(c,1260,380,1440,"#26557299");
  c.drawImage(sheet,0,0,W,H);
  energize(c,t);
  c.fillStyle = "rgba(1,10,17,"+ .82*(open-settle) +")";
  c.fillRect(0,0,W,H);
  windows.forEach((box,i) => plate(c,box,i,t,tilt,scale/.44,settle));
  if (t>10.7) {
    const progress = cue(t,10.7,13.35);
    const scan = c.createLinearGradient(0,-40,0,H+40);
    const band = .06+.88*progress;
    scan.addColorStop(band-.06, "#66ffdf00");
    scan.addColorStop(band, "#9dffe777");
    scan.addColorStop(band+.035, "#66ffdf00");
    c.globalAlpha = Math.sin(Math.PI*progress);
    c.fillStyle = scan;
    c.fillRect(0,0,W,H);
  }
  c.restore();

  const shade = c.createLinearGradient(0,0,1920,0);
  shade.addColorStop(0,"#020912df");
  shade.addColorStop(.26,"#02091285");
  shade.addColorStop(.49,"#02091200");
  shade.addColorStop(1,"#02091216");
  c.fillStyle=shade;
  c.fillRect(0,0,1920,1080);
  const vignette = c.createRadialGradient(1040,540,400,1040,540,1180);
  vignette.addColorStop(0,"#01071400");
  vignette.addColorStop(1,"#010714ad");
  c.fillStyle=vignette;
  c.fillRect(0,0,1920,1080);
  if (pull < 1) {
    const lower = c.createLinearGradient(0,485,0,1050);
    lower.addColorStop(0,"transparent");
    lower.addColorStop(1,"#010912f5");
    c.globalAlpha = 1-pull;
    c.fillStyle = lower;
    c.fillRect(0,485,1920,595);
    c.globalAlpha = 1;
  }
  subtitle(t,-.32,3.08,"E–101   /   SYNTHETIC PLAN","A small symbol.","A large sheet.");
  subtitle(t,3.15,8.91,"01    /    SOURCE PIXELS","Split at","full scale.",tile+" × "+tile+" px per tile");
  subtitle(t,9,15,"02    /    SHEET COVERAGE",windows.length+" tiles.","No gaps.",overlap+" px minimum overlap");
  c.globalAlpha = cue(t,3.3,4.1);
  type(c, "E–101     /     SYNTHETIC LIGHTING PLAN",165,143,21,"#b6d3e0");
  type(c, W.toLocaleString("en-US")+" × "+H.toLocaleString("en-US")+" PX",1754,143,21,"#b6d3e0","right");
  c.globalAlpha = 1;
}

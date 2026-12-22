// Original synthetic electrical plan. All drawing units are source pixels.
const { sheet_px: [W, H], windows, tile_size: tile, minimum_overlap: overlap } = window.example;
const brass = "#ffbf71", frost = "#ddf7ff", aqua = "#68f5db";
const circuits = [];

function line(c, points, ink, width = 2) {
  c.beginPath();
  for (const [x, y] of points) c.lineTo(x, y);
  c.lineWidth = width;
  c.strokeStyle = ink;
  c.stroke();
}

function ring(c, x, y, r, ink, width = 2) {
  c.strokeStyle = ink;
  c.lineWidth = width;
  c.beginPath();
  c.arc(x, y, r, 0, Math.PI * 2);
  c.stroke();
}

function type(c, str, x, y, size, ink, align = "left", face = "monospace") {
  c.fillStyle = ink;
  c.textAlign = align;
  c.font = size + "px " + face;
  c.fillText(str, x, y);
}

function lamp(c, x, y, ink, weight) {
  ring(c, x, y, 25, ink, weight);
  for (const dir of [-1, 1]) {
    line(c, [[x-18, y-18*dir], [x+18, y+18*dir]], ink, weight);
  }
}

function plan() {
  const canvas = document.createElement("canvas");
  canvas.width = W * 2;
  canvas.height = H * 2;
  const c = canvas.getContext("2d");
  c.scale(2, 2);
  const blue = "#749bb8", grey = "#52758b", pale = "#b3d0dd";
  const stroke = (points, ink, size) => line(c, points, ink, size);
  function rect(x, y, w, h, ink, width = 2) {
    c.strokeStyle = ink;
    c.lineWidth = width;
    c.strokeRect(x, y, w, h);
  }
  function wall(points) {
    stroke(points, pale, 19);
    stroke(points, "#476679", 12);
    stroke(points, "#263f4e", 8);
  }
  function door(x, y, dir) {
    c.save();
    c.translate(x, y);
    c.scale(1, dir);
    stroke([[0,0], [0,-120]], pale, 6);
    c.beginPath();
    c.arc(0, 0, 120, -Math.PI/2, 0);
    c.lineWidth = 2;
    c.strokeStyle = blue;
    c.stroke();
    c.restore();
  }
  // Dimension strings and column grid.
  rect(28, 28, W-56, H-56, blue, 3);
  rect(42, 42, W-84, H-84, grey);
  const bays = [175, 870, 1630, 2325];
  for (let i = 0; i < bays.length; i++) {
    const x = bays[i];
    ring(c, x, 95, 23, pale);
    type(c, "ABCD"[i], x, 104, 26, pale, "center");
    stroke([[x,118], [x,202]], blue);
    stroke([[x-12,168], [x+12,144]], pale, 4);
    c.setLineDash([48,10,8,10]);
    stroke([[x,212],[x,1410]], grey);
    c.setLineDash([]);
    if (i) type(c, ["","6 950","7 600","6 950"][i], (bays[i-1]+x)/2, 140, 26, pale, "center");
  }
  stroke([[135,156],[2364,156]], blue);
  for (const [i,y] of [230,715,950,1380].entries()) {
    ring(c, 98, y, 23, pale);
    type(c, String(i+1), 98, y+9, 26, pale, "center");
    c.setLineDash([48,10,8,10]);
    stroke([[121,y],[2412,y]], grey);
    c.setLineDash([]);
    stroke([[2375,y+13],[2401,y-13]], pale, 4);
  }
  stroke([[2388,194],[2388,1410]], blue);
  wall([[175,230],[2325,230],[2325,1380],[175,1380],[175,230]]);
  for (const [i, name] of ["STUDIO","MEETING","OFFICE","DESIGN","LIBRARY","OFFICE"].entries()) {
    const j = i % 3, x = bays[j], end = bays[j+1], mid = (x+end)/2;
    const upper = i < 3, y = upper ? 715 : 950, outer = upper ? 230 : 1380;
    if (j) wall([[x,outer],[x,y]]);
    wall([[x,y],[mid-60,y]]);
    wall([[mid+60,y],[end,y]]);
    door(mid-60, y, upper ? 1 : -1);
    for (const dx of [-110, 110]) {
      stroke([[mid+dx-90,outer],[mid+dx+90,outer]], "#102230", 21);
      for (const offset of [-6, 6]) stroke([[mid+dx-90,outer+offset],[mid+dx+90,outer+offset]], pale);
    }
    const cy = (y+outer)/2;
    type(c, name+"  /  10"+(i+1), mid, cy+7, 23, pale, "center");
    // Furniture, switches and receptacles.
    for (const px of [x+45,end-103]) {
      rect(px,cy-133,58,266,grey);
      for (const d of [-90,0,90]) {
        const tx = px < mid ? px+61 : px-40;
        rect(tx,cy+d-24,37,48,grey);
        stroke([[px,cy+d-44],[px+58,cy+d-44]], grey);
      }
      ring(c, px+29, outer+(upper?30:-30), 12, pale, 2.5);
      for (const dx of [24,34]) stroke([[px+dx,outer],[px+dx,outer+(upper?48:-48)]],pale);
    }
    type(c, "S", mid+86, y+(upper?-24:46), 31, frost);
    for (const dy of [-1,1]) {
      const py = cy + dy * (upper ? 121 : 103);
      const a = x+168, b = end-168;
      const cable = Array.from({length: 41}, (_, k) => [a+(b-a)*k/40, py-39*Math.sin(Math.PI*k/40)]);
      circuits.push(cable);
      c.setLineDash([15,7]);
      stroke(cable, blue, 2.5);
      c.setLineDash([]);
      for (const px of [a,b]) {
        lamp(c, px, py, frost, 4);
        type(c, "L"+(j+1), px+33, py+31, 20, pale);
      }
    }
    c.setLineDash([13,7]);
    stroke([[end-168,cy-75],[end-168,cy+75]], blue);
    stroke([[end-168,cy+(upper?149:-132)],[mid+105,y+(upper?-45:54)]], blue);
    c.setLineDash([]);
  }
  for (let x=350; x<=2150; x+=360) {
    lamp(c, x, 831, frost, 4);
    if (x<2150) stroke([[x+25,831],[x+335,831]], blue);
  }
  rect(83,1442,2334,93,pale);
  for (const x of [415,1620,1940]) stroke([[x,1442],[x,1535]],blue);
  type(c,"E–101",127,1507,52,frost);
  type(c,"LEVEL 01    /    LIGHTING PLAN",470,1503,37,pale);
  type(c,"REV   01",1688,1500,30,pale);
  type(c,"SYNTHETIC SHEET",1995,1500,31,pale);
  return canvas;
}
const sheet = plan();

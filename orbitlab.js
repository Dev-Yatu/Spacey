(() => {
  const canvas = document.getElementById('orbitCanvas');
  const ctx = canvas.getContext('2d');
  const altitude = document.getElementById('altitude');
  const speed = document.getElementById('speed');
  const altitudeOut = document.getElementById('altitudeOut');
  const speedOut = document.getElementById('speedOut');
  const escapeOut = document.getElementById('escapeOut');
  const circularOut = document.getElementById('circularOut');
  const statusOut = document.getElementById('statusOut');
  const reset = document.getElementById('resetOrbit');

  // SI constants; this is an idealised two-body model, not an ephemeris.
  const MU = 3.986004418e14; // Earth gravitational parameter, m^3/s^2
  const RE = 6371e3;
  let resizeTimer;

  function fmt(value, digits=2) { return Number(value).toFixed(digits); }

  function simulate() {
    const r0 = RE + Number(altitude.value) * 1000;
    const v0 = Number(speed.value) * 1000;
    const vc = Math.sqrt(MU / r0);
    const ve = Math.sqrt(2 * MU / r0);
    altitudeOut.textContent = `${altitude.value} km`;
    speedOut.textContent = `${fmt(v0 / 1000)} km/s`;
    escapeOut.textContent = `${fmt(ve / 1000)} km/s`;
    circularOut.textContent = `${fmt(vc / 1000)} km/s`;

    const energy = v0*v0/2 - MU/r0;
    const bound = energy < 0;
    statusOut.textContent = Math.abs(v0-vc) < 120 ? 'Near-circular' : (bound ? 'Bound orbit' : 'Escape trajectory');
    statusOut.style.color = bound ? '#91d6b0' : '#f0c879';

    // Velocity-Verlet integration. Start at x=r0, y=0 with tangential velocity.
    // The time step is scaled to the orbital timescale for a stable illustration.
    const period = 2 * Math.PI * Math.sqrt(r0*r0*r0 / MU);
    const dt = Math.min(12, Math.max(1.5, period / 900));
    const points = [];
    let x = r0, y = 0, vx = 0, vy = v0;
    let ax = -MU*x/Math.pow(x*x+y*y, 1.5);
    let ay = -MU*y/Math.pow(x*x+y*y, 1.5);
    const maxSteps = 1800;
    for (let i=0; i<maxSteps; i++) {
      points.push([x, y]);
      const xn = x + vx*dt + 0.5*ax*dt*dt;
      const yn = y + vy*dt + 0.5*ay*dt*dt;
      const rn = Math.hypot(xn, yn);
      if (!Number.isFinite(rn) || rn < RE*0.75 || rn > r0*10) break;
      const axn = -MU*xn/Math.pow(rn,3);
      const ayn = -MU*yn/Math.pow(rn,3);
      vx += 0.5*(ax+axn)*dt;
      vy += 0.5*(ay+ayn)*dt;
      x=xn; y=yn; ax=axn; ay=ayn;
    }
    draw(points, r0);
  }

  function draw(points, r0) {
    const w = canvas.width, h = canvas.height;
    ctx.clearRect(0,0,w,h);
    ctx.fillStyle = '#0a111a'; ctx.fillRect(0,0,w,h);
    // subtle grid
    ctx.strokeStyle = '#233443'; ctx.lineWidth=1;
    for(let x=0;x<w;x+=34){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,h);ctx.stroke();}
    for(let y=0;y<h;y+=34){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();}
    const maxR = Math.max(RE*1.8, ...points.map(p=>Math.hypot(p[0],p[1])))*1.12;
    const scale = Math.min((w-50)/(2*maxR),(h-50)/(2*maxR));
    const cx=w/2, cy=h/2;
    // Earth
    ctx.beginPath();ctx.arc(cx,cy,RE*scale,0,Math.PI*2);
    const grad=ctx.createRadialGradient(cx-RE*scale*.25,cy-RE*scale*.25,2,cx,cy,RE*scale);
    grad.addColorStop(0,'#70b9dc');grad.addColorStop(.75,'#2d719c');grad.addColorStop(1,'#15324a');
    ctx.fillStyle=grad;ctx.fill();
    ctx.strokeStyle='#7acbff66';ctx.lineWidth=1;ctx.stroke();
    // Initial altitude marker
    ctx.beginPath();ctx.arc(cx+r0*scale,cy,3,0,Math.PI*2);ctx.fillStyle='#f0c879';ctx.fill();
    if(points.length>1){
      ctx.beginPath();
      points.forEach((p,i)=>{const px=cx+p[0]*scale, py=cy-p[1]*scale;if(i===0)ctx.moveTo(px,py);else ctx.lineTo(px,py);});
      ctx.strokeStyle='#78c8ff';ctx.lineWidth=2;ctx.stroke();
      const p=points[points.length-1];
      ctx.beginPath();ctx.arc(cx+p[0]*scale,cy-p[1]*scale,3.5,0,Math.PI*2);ctx.fillStyle='#f0c879';ctx.fill();
    }
    ctx.fillStyle='#8da4b5';ctx.font='11px monospace';ctx.fillText('EARTH-CENTRED INERTIAL FRAME (IDEALISED)',12,h-12);
  }

  function fitCanvas() {
    const rect=canvas.getBoundingClientRect();
    const dpr=Math.min(window.devicePixelRatio||1,2);
    canvas.width=Math.max(320,Math.round(rect.width*dpr));
    canvas.height=Math.round(canvas.width*420/680);
    ctx.setTransform(1,0,0,1,0,0);
    simulate();
  }
  altitude.addEventListener('input', simulate);
  speed.addEventListener('input', simulate);
  reset.addEventListener('click', () => {
    altitude.value=400;
    speed.value=fmt(Math.sqrt(MU/(RE+400e3))/1000,2);
    simulate();
  });
  window.addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer=setTimeout(fitCanvas,100); });
  fitCanvas();
})();

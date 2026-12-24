/* Vela: Sprachassistenten-Kugel in reinem WebGL2, ohne Bibliothek.
   const orb = createOrb(canvas);  orb.state = 'listen';  orb.level = 0..1;  orb.bands = Float32Array(16)  */
const STATES = ['idle', 'listen', 'think', 'speak'];
const isColor = h => /^#[0-9a-f]{6}$/i.test(h);
const hex = h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2);

const COMMON = `#version 300 es
precision highp float;
uniform vec4 w; uniform float ph,spin,swirl,lvl; uniform vec2 view; uniform vec3 c1,c2; uniform float px;
vec3 mod289(vec3 x){return x-floor(x/289.)*289.;} vec4 mod289(vec4 x){return x-floor(x/289.)*289.;}
vec4 perm(vec4 x){return mod289((x*34.+1.)*x);}
float snoise(vec3 v){const vec2 C=vec2(1./6.,1./3.);vec3 i=floor(v+dot(v,C.yyy)),x0=v-i+dot(i,C.xxx),g=step(x0.yzx,x0.xyz),l=1.-g,i1=min(g,l.zxy),i2=max(g,l.zxy),
 x1=x0-i1+C.x,x2=x0-i2+C.y,x3=x0-.5;i=mod289(i);vec4 p=perm(perm(perm(i.z+vec4(0,i1.z,i2.z,1))+i.y+vec4(0,i1.y,i2.y,1))+i.x+vec4(0,i1.x,i2.x,1));
 vec3 ns=vec3(.285714285714,-.928571428571,.142857142857);vec4 j=p-49.*floor(p*ns.z*ns.z),x_=floor(j*ns.z),y_=floor(j-7.*x_),x=x_*ns.x+ns.y,y=y_*ns.x+ns.y,h=1.-abs(x)-abs(y);
 vec4 b0=vec4(x.xy,y.xy),b1=vec4(x.zw,y.zw),s0=floor(b0)*2.+1.,s1=floor(b1)*2.+1.,sh=-step(h,vec4(0));vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy,a1=b1.xzyw+s1.xzyw*sh.zzww;
 vec3 p0=vec3(a0.xy,h.x),p1=vec3(a0.zw,h.y),p2=vec3(a1.xy,h.z),p3=vec3(a1.zw,h.w);vec4 n=1.79284291400159-.85373472095314*vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3));
 p0*=n.x;p1*=n.y;p2*=n.z;p3*=n.w;vec4 m=max(.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.);m*=m;return 42.*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));}
/* Verformung der Hülle: jeder Zustand hat eine eigene Bewegungsschrift */
float lift(vec3 n){
  float lat=asin(clamp(n.y,-1.,1.)),d=acos(clamp(n.z,-1.,1.));
  float idle=.045*snoise(n*1.4+vec3(0,ph*.22,0));                                              // ruhiges Atmen
  float lis=-.07+lvl*.11*sin(d*12.+ph*5.)*smoothstep(0.,.7,d);                                 // Wellen laufen nach innen
  float thi=.15*snoise(n*2.1+vec3(ph*.45))+.045*sin(lat*9.+ph*3.);                             // Bänder verdrehen sich
  float spk=.02+lvl*(.27*snoise(n*2.2-vec3(0,0,ph*1.5))+.09*sin(d*9.-ph*8.));                  // Wellen laufen nach aussen
  return dot(w,vec4(idle,lis,thi,spk));
}
vec3 turn(vec3 n){float a=spin+swirl*sin(asin(clamp(n.y,-1.,1.))*4.);n.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*n.xz;float b=.38;n.yz=mat2(cos(b),-sin(b),sin(b),cos(b))*n.yz;return n;}
/* ein Licht von links oben gibt der Hülle Volumen */
float lamp(vec3 n){float d=dot(n,normalize(vec3(-.50,.62,.60)))*.5+.5;return .22+1.35*d*d*d;}
vec4 proj(vec3 p){float k=2.35/(4.4-p.z);return vec4(p.xy*k*view,0,1);}
`;
const FRAG_COLOR = `#version 300 es
precision highp float; in vec4 col; out vec4 o; void main(){o=vec4(col.rgb*col.a,1);}`;
const SHADERS = {
  dots: [COMMON + `uniform float count; out vec4 col;
void main(){float i=float(gl_VertexID),y=1.-2.*(i+.5)/count,r=sqrt(1.-y*y),a=i*2.399963;vec3 n=turn(vec3(r*cos(a),y,r*sin(a)));float h=lift(n);vec3 p=n*(1.+h);
 gl_Position=proj(p);float f=smoothstep(-1.,1.,p.z),rim=1.-abs(n.z);gl_PointSize=px*(1.1+1.5*f+6.*max(h,0.));
 col=vec4(mix(c1,c2,clamp(rim*.55+h*2.6+.08,0.,1.)),(.05+.80*f*f*lamp(n)+.34*rim*rim*rim)*(.80+lvl*.6));}`,
    `#version 300 es
precision highp float; in vec4 col; out vec4 o; void main(){float d=length(gl_PointCoord-.5);o=vec4(col.rgb*col.a*smoothstep(.5,.12,d)*1.5,1);}`],
  lines: [COMMON + `uniform float rows,segs; out vec4 col;
void main(){int id=gl_VertexID/2;float row=floor(float(id)/segs),s=mod(float(id),segs)+float(gl_VertexID&1),lat=((row+.5)/rows-.5)*3.0,a=s/segs*6.2831853;
 vec3 n=turn(vec3(cos(lat)*cos(a),sin(lat),cos(lat)*sin(a)));float h=lift(n);vec3 p=n*(1.+h);gl_Position=proj(p);float f=smoothstep(-1.,1.,p.z),rim=1.-abs(n.z);
 col=vec4(mix(c1,c2,clamp(rim*.45+h*3.+.05,0.,1.)),(.03+.66*f*f*lamp(n)+.16*rim*rim)*(.85+lvl*.6));}`, FRAG_COLOR],
  quad: [`#version 300 es
out vec2 uv; void main(){vec2 p=vec2(gl_VertexID%2,gl_VertexID/2)*2.-1.;uv=p;gl_Position=vec4(p,0,1);}`, COMMON + `in vec2 uv; out vec4 o; uniform float plasma,glow;
void main(){vec2 q=uv/view/(2.35/4.4);float r=length(q);vec3 c=c1*(mix(.13,.05,plasma)*exp(-r*r*2.2)+.035*exp(-r*r*.55))*(glow+lvl*1.3);
 if(plasma>.0){vec2 e=q/max(r,1e-4);float R=1.03*(1.+lift(normalize(vec3(e,.08))));float x=r/R;
  if(x<1.){float z=sqrt(1.-x*x);vec3 n=vec3(q/R,z),m=turn(n);float a=snoise(m*1.5+vec3(ph*.18,0,-ph*.12)),b=snoise(m*3.1+a*1.3+vec3(0,ph*.3,0)),f=pow(1.-z,2.2);
   float vein=pow(1.-abs(b),7.),h=lift(n);vec3 s=(c1*(.05+.40*smoothstep(-.5,.9,a))+c2*(vein*.42+max(h,0.)*.7))*lamp(n)+mix(c1,c2,.5)*f*1.1;c+=s*smoothstep(1.,.985,x)*(.8+lvl*.35);}}
 o=vec4(c,1);}`],
  rings: [COMMON + `uniform mat3 M[3]; uniform vec4 ring[3]; uniform float roll[3]; uniform float band[16]; out vec4 col;
void main(){int id=gl_VertexID/6,c=gl_VertexID%6,k=id/144;float i=float(id%144),a=i/144.*6.2831853+roll[k];vec4 R=ring[k];           // R: Radius, Länge, Ausschlag, Deckkraft
 float m=abs(mod(i,72.)/36.-1.)*15.;int b=int(m);float v=mix(band[b],band[min(b+1,15)],fract(m));float major=mod(i,12.)<.5?1.:0.;
 float side=(c==1||c==2||c==4)?1.:-1.,out_=(c==2||c==4||c==5)?1.:0.;float len=R.y*(1.+major*.9)+v*R.z;vec2 e=vec2(cos(a),sin(a)),t=vec2(-e.y,e.x);
 vec3 p=M[k]*vec3(e*(R.x+out_*len)+t*side*.0052,0);gl_Position=proj(p);float arc=mix(1.,smoothstep(-.2,.9,sin(a*1.+float(k)*2.1)),w.z);
 float hide=p.z<0.&&length(p.xy)<.98?.12:1.;col=vec4(mix(c1,c2,clamp(.35+v*.8+major*.3,0.,1.)),R.w*(.55+major*.45)*arc*hide*(.55+.45*smoothstep(-1.5,1.5,p.z)));}`, FRAG_COLOR],
  down: [null, `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D s; uniform vec2 d; void main(){vec2 u=uv*.5+.5;vec4 c=texture(s,u)*4.;for(int i=0;i<4;i++){vec2 k=vec2(i%2,i/2)*2.-1.;c+=texture(s,u+k*d);}o=c/8.;}`],
  up: [null, `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D s; uniform vec2 d; void main(){vec2 u=uv*.5+.5;vec4 c=vec4(0);for(int i=0;i<8;i++){float a=float(i)*.785398;float q=i%2==0?1.:2.;c+=texture(s,u+vec2(cos(a),sin(a))*d*(i%2==0?2.:1.414))*q;}o=c/12.;}`],
  final: [null, `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D s,b; uniform float expo; void main(){vec2 u=uv*.5+.5;vec3 c=texture(s,u).rgb+texture(b,u).rgb*.85;c=1.-exp(-c*expo);
 float m=max(c.r,max(c.g,c.b));c=mix(c,vec3(m),smoothstep(.82,1.,m)*.35);c=pow(c,vec3(1./2.2));float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5;c=max(c+n/200.*step(.002,m),0.);o=vec4(c,clamp(max(c.r,max(c.g,c.b)),0.,1.));}`],
};
SHADERS.down[0] = SHADERS.up[0] = SHADERS.final[0] = SHADERS.quad[0];

function createOrb(canvas, opts = {}) {
  const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'high-performance' });
  if (!gl) return null;
  let half, P, targets = [], W = 0, H = 0, lost = false;
  function build() {                                          // auch nach einem Grafik-Reset erneut aufgerufen
  half = gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'); P = {}; targets = []; W = H = 0;
  for (const [name, [v, f]] of Object.entries(SHADERS)) {
    const p = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) {
      const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(name + ': ' + gl.getShaderInfoLog(s));
      gl.attachShader(p, s);
    }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(name + ': ' + gl.getProgramInfoLog(p));
    const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i).name; u[a.replace('[0]', '')] = gl.getUniformLocation(p, a); }
    P[name] = { p, u };
  }
  gl.bindVertexArray(gl.createVertexArray());
  }
  build();
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; });
  canvas.addEventListener('webglcontextrestored', () => { build(); lost = false; });
  const target = (w, h) => {
    const tex = gl.createTexture(), fb = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, half ? gl.RGBA16F : gl.RGBA8, w, h, 0, gl.RGBA, half ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0); return { tex, fb, w, h };
  };
  const dpr = () => Math.min(devicePixelRatio || 1, opts.maxDpr || 2);
  function resize() {
    const w = Math.max(2, Math.round(canvas.clientWidth * dpr())), h = Math.max(2, Math.round(canvas.clientHeight * dpr()));
    if (w === W && h === H) return; W = canvas.width = w; H = canvas.height = h;
    targets.forEach(t => { gl.deleteTexture(t.tex); gl.deleteFramebuffer(t.fb); });
    targets = [target(w, h)]; for (let i = 1; i < 7; i++) targets.push(target(Math.max(2, w >> i), Math.max(2, h >> i)));
  }
  let state = 'idle', c1 = '#ff4a2b', c2 = '#ffc7a8', raf = 0;
  const orb = {
    get state() { return state; }, set state(s) { if (STATES.includes(s)) state = s; },
    get c1() { return c1; }, set c1(v) { if (isColor(v)) c1 = v; }, get c2() { return c2; }, set c2(v) { if (isColor(v)) c2 = v; },
    level: 0, bands: new Float32Array(16), form: 'dots', glow: 1, tempo: 1, calm: false, yaw: 0, running: false };
  const W4 = [1, 0, 0, 0]; let ph = 0, spin = 0, swirl = 0, lvl = 0, last = 0;
  const cur = { c1: hex(orb.c1), c2: hex(orb.c2) };
  // Ringe je Zustand: Radius, Strichlänge, Ausschlag, Deckkraft
  const RING = { idle: [[1.46, .020, 0, .50], [1.46, .010, 0, 0], [1.46, .010, 0, 0]], listen: [[1.34, .022, .20, .95], [1.60, .008, 0, .30], [1.34, .010, 0, 0]],
    think: [[1.30, .030, 0, .85], [1.43, .030, 0, .75], [1.56, .030, 0, .65]], speak: [[1.38, .018, .34, 1], [1.33, .010, -.12, .55], [1.72, .006, 0, .22]] };
  const rc = RING.idle.map(r => [...r]), tilt = [[1.24, .18], [1.24, .18], [1.24, .18]], roll = [0, 0, 0];
  const near = (a, target) => target + Math.round((a - target) / Math.PI) * Math.PI;                 // Ring ist nach 180° deckungsgleich
  const mat = ([x, y]) => { const a = Math.cos(x), b = Math.sin(x), c = Math.cos(y), d = Math.sin(y); return [c, b * d, -a * d, 0, a, b, d, -b * c, a * c]; };
  function use(name) {
    const { p, u } = P[name]; gl.useProgram(p); if (u.w) gl.uniform4fv(u.w, W4);
    for (const [k, v] of [['ph', ph], ['spin', spin + orb.yaw], ['swirl', swirl], ['lvl', lvl], ['px', dpr() * Math.min(canvas.clientWidth, canvas.clientHeight) / 760], ['glow', .75 + .25 * orb.glow]]) if (u[k]) gl.uniform1f(u[k], v);
    if (u.view) { const s = Math.min(W, H); gl.uniform2f(u.view, s / W, s / H); } if (u.c1) gl.uniform3fv(u.c1, cur.c1); if (u.c2) gl.uniform3fv(u.c2, cur.c2); return u;
  }
  const to = t => { gl.bindFramebuffer(gl.FRAMEBUFFER, t ? t.fb : null); gl.viewport(0, 0, t ? t.w : W, t ? t.h : H); };
  orb.step = dt => {
    dt = Math.min(dt, .05) * (orb.calm ? .35 : 1); const k = 1 - Math.exp(-dt * 5), i = STATES.indexOf(orb.state);
    W4.forEach((v, j) => W4[j] = v + ((j === i ? 1 : 0) - v) * k); lvl += (orb.level * (orb.calm ? .3 : 1) - lvl) * (1 - Math.exp(-dt * 16));
    ph += dt * orb.tempo; spin += dt * orb.tempo * (.12 + .25 * W4[2]); swirl += (W4[2] > .02 ? dt * orb.tempo * W4[2] * .9 : 0); if (orb.state !== 'think') swirl *= Math.exp(-dt * 1.6);
    const a = hex(orb.c1), b = hex(orb.c2); for (let j = 0; j < 3; j++) { cur.c1[j] += (a[j] - cur.c1[j]) * k; cur.c2[j] += (b[j] - cur.c2[j]) * k; }
    RING[orb.state].forEach((r, n) => r.forEach((v, j) => rc[n][j] += (v - rc[n][j]) * k));
    const sp = [[1.0, .55], [-.75, .95], [.6, -1.15]];
    tilt.forEach((t, n) => { if (orb.state === 'think') { t[0] += dt * orb.tempo * sp[n][0]; t[1] += dt * orb.tempo * sp[n][1]; } else { const g = orb.state === 'idle' ? [1.24, .18] : [0, 0]; for (const j of [0, 1]) t[j] += (near(t[j], g[j]) - t[j]) * k; } });
    roll.forEach((v, n) => roll[n] = v + dt * orb.tempo * [.10, -.16, .22][n] * (1 - .9 * (W4[1] + W4[3])));
  };
  orb.draw = () => {
    if (lost) return; resize(); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); to(targets[0]); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    let u = use('quad'); gl.uniform1f(u.plasma, orb.form === 'plasma' ? 1 : 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    if (orb.form === 'dots') { u = use('dots'); gl.uniform1f(u.count, 11000); gl.drawArrays(gl.POINTS, 0, 11000); }
    if (orb.form === 'lines') { u = use('lines'); gl.uniform1f(u.rows, 72); gl.uniform1f(u.segs, 200); gl.drawArrays(gl.LINES, 0, 72 * 200 * 2); }
    u = use('rings'); gl.uniformMatrix3fv(u.M, false, tilt.flatMap(mat)); gl.uniform4fv(u.ring, rc.flat()); gl.uniform1fv(u.roll, roll); gl.uniform1fv(u.band, orb.bands); gl.drawArrays(gl.TRIANGLES, 0, 3 * 144 * 6);
    gl.disable(gl.BLEND);                                                                            // Leuchten: verkleinern, dann weich addieren
    const pass = (name, src, dst) => { const q = use(name); to(dst); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, src.tex); gl.uniform1i(q.s, 0); gl.uniform2f(q.d, 1 / src.w, 1 / src.h); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
    for (let i = 1; i < 7; i++) pass('down', targets[i - 1], targets[i]);
    gl.enable(gl.BLEND); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE); gl.blendColor(0, 0, 0, .55); for (let i = 6; i > 1; i--) pass('up', targets[i], targets[i - 1]); gl.disable(gl.BLEND);
    u = use('final'); to(null); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, targets[0].tex); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, targets[1].tex);
    gl.uniform1i(u.s, 0); gl.uniform1i(u.b, 1); gl.uniform1f(u.expo, 1.25 * orb.glow); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.activeTexture(gl.TEXTURE0);
  };
  const loop = now => { if (!orb.running) return; orb.onframe?.(now / 1000); orb.step((now - last) / 1000 || 0); last = now; orb.draw(); raf = requestAnimationFrame(loop); };
  orb.start = () => { if (!orb.running) { orb.running = true; last = performance.now(); raf = requestAnimationFrame(loop); } };
  orb.stop = () => { orb.running = false; cancelAnimationFrame(raf); };
  return orb;
}

// arana.js · lee un mensaje, reparte cada palabra en 6 hilos y teje la tela. Lo usan el reel y la herramienta de regalo.
(function(){
const PARTES=[
 {k:'quien',n:'QUIÉN ES',c:[255,207,74],q:'¿Quién quieres que sea?',e:'Eres contable y llevas veinte años con autónomos.'},
 {k:'pide',n:'QUÉ LE PIDES',c:[255,79,135],q:'¿Qué tiene que hacer, en una frase?',e:'Escríbeme el correo para avisar de la subida de precios.'},
 {k:'contexto',n:'TU NEGOCIO',c:[72,190,255],q:'¿Qué tiene que saber de tu negocio?',e:'Somos una gestoría de barrio, mis clientes son bares y tiendas.'},
 {k:'ejemplo',n:'UN EJEMPLO',c:[190,150,255],q:'¿Cómo es algo que ya te guste?',e:'Por ejemplo, me gusta como el correo del año pasado: corto y directo.'},
 {k:'reglas',n:'TUS REGLAS',c:[255,146,60],q:'¿Qué no puede hacer?',e:'No inventes cifras. Máximo ocho líneas.'},
 {k:'entrega',n:'CÓMO LO QUIERES',c:[80,230,165],q:'¿Cómo te lo tiene que entregar?',e:'Entrégamelo en un solo texto, listo para copiar.'}];
const RX={
 quien:[[/\b(eres|act[uú]a como|haz de|comp[oó]rtate como|ponte en el papel|tu papel)\b/i,5]],
 pide:[[/\b(h[aá]zme|haz|cr[eé]a(me)?|escr[ií]be(me)?|redacta(me)?|prep[aá]ra(me)?|dame|quiero|necesito|dise[ñn]a(me)?|m[oó]nta(me)?|res[uú]me(me)?|anal[ií]za(me)?|organ[ií]za(me)?|cont[eé]sta(me)?|b[uú]sca(me)?|calc[uú]la(me)?|trad[uú]ce(me)?|corr[ií]ge(me)?|ay[uú]dame)/i,3]],
 contexto:[[/\bmis? (negocio|empresa|tienda|clientes?|equipo|sector|local|web actual)\b/i,3],[/\b(se llama|est[aá] en|estamos en|somos|soy|vendo|vendemos|trabajamos?|tengo|tenemos|llevamos|abrimos|facturamos)\b/i,2],[/\b(ahora mismo|el problema|hasta ahora)\b/i,2],[/\b(reservan|compran|piden|preguntan)\b/i,2]],
 ejemplo:[[/\b(por ejemplo|ejemplo)\b/i,6],[/\b(me gusta|al estilo|parecid[oa] a|insp[ií]rate|igual que|referencia|del tipo)\b/i,4]],
 reglas:[[/\bno (inventes|uses|pongas|digas|quiero|metas|repitas|hagas|menciones|des|escribas|toques|borres)\b/i,6],[/\b(nunca|evita|obligatorio|prohibid[oa]|como mucho|m[aá]ximo|m[ií]nimo|menos de|m[aá]s de)\b/i,4],[/\bsiempre\b/i,2],[/\b(solo|sin)\b/i,1]],
 entrega:[[/\b(entr[eé]ga|devu[eé]lve|p[aá]sa)(me|mel[oa]|l[oa])?\b/i,5],[/\ben (un|una) (solo |sola )?(archivo|tabla|documento|pdf|hoja|lista|correo|texto|mensaje)\b/i,4],[/\b(formato|index\.html|excel|word|listo para copiar)\b/i,3],[/\ben (\d+|dos|tres|cinco|diez) (l[ií]neas|puntos|palabras|pasos)\b/i,4]]};
const VAC=new Set('el la los las un una unos unas de del que a en y o al con por para mi tu su mis tus sus te me se lo le no es si muy más como entre desde sobre este esta esto ni soy eres somos está hay'.split(' '));
function analiza(txt){
 const W=[],n=[0,0,0,0,0,0];let pos=0;
 // por frases; dentro de cada frase, por trozos entre comas. Un trozo sin pistas sigue con lo del anterior
 for(const fr of txt.split(/(?<=[.!?\n])(?=\s|$)/)){let ant=-1,it=0;
  for(const tr of fr.split(/(?<=[,;:])(?=\s)/)){
   let m=0,s=ant;PARTES.forEach((p,i)=>{let v=0;for(const[r,w]of RX[p.k])if(r.test(tr))v+=w;if(v>m){m=v;s=i}});
   if(it&&m&&m<3&&ant>=0)s=ant;
   ant=s;it++;
   for(const w of tr.split(/\s+/).filter(Boolean)){const li=w.replace(/^[.,;:!?¿¡"«»()]+|[.,;:!?¿¡"«»()]+$/g,'');W.push({w,li,p:s,k:!!li&&li.length>2&&!VAC.has(li.toLowerCase()),fr:pos});if(s>=0)n[s]++}
  }pos++}
 return{W,n,tiene:n.map(x=>x>0),hilos:n.filter(x=>x>0).length}
}
const az=s=>()=>(s=(s*16807)%2147483647)/2147483647,cl=x=>Math.max(0,Math.min(1,x)),io=x=>{x=cl(x);return x*x*(3-2*x)},out=x=>1-Math.pow(1-cl(x),3);
const rg=(c,a)=>`rgba(${c[0]},${c[1]},${c[2]},${a})`;
function Tela(o){
 const {cx,cy,R}=o,FU=o.fuente||'B',NS=48,NR=o.anillos||24,r0=az(11),J=[],e=R/360;
 const rad=j=>(34+j*17+j*j*1.15)*e;
 for(let i=0;i<NS;i++){const f=[];for(let j=0;j<NR;j++)f.push({a:(i+(r0()-.5)*.34)/NS*Math.PI*2-Math.PI/2-Math.PI/6,r:rad(j)*(1+(r0()-.5)*.07)});J.push(f)}
 const sec=i=>Math.floor(i/8)%6;
 // pelusa: hilos cruzados dentro de cada zona, para que al llenarse se vea tupida
 const PE=[];for(let s=0;s<6;s++)for(let k=0;k<150;k++){const i=s*8+Math.floor(r0()*8),j=2+Math.floor(r0()*12),i2=Math.min(s*8+7,Math.max(s*8,i+Math.round((r0()-.5)*7))),j2=Math.max(1,Math.min(15,j+Math.round((r0()-.5)*9)));PE.push([s,i,j,i2,j2,r0()])}
 const polvo=Array.from({length:130},()=>[r0()*o.w,r0()*o.h,r0()*1.7+.4,r0()*6.3,r0()]);
 let N=[],nom=[];
 const self={PARTES,centro(s){const a=(s*60)*Math.PI/180-Math.PI/2;return[cx+Math.cos(a)*R*.56,cy+Math.sin(a)*R*.56]},
 etiqueta(s,m){const a=(s*60)*Math.PI/180-Math.PI/2;return[cx+Math.cos(a)*R*(m||1.02),cy+Math.sin(a)*R*(m||1.02)]},
 // W = palabras analizadas; cada una lleva su momento T
 pon(W,x){const r=az(29),cj=[0,1,2,3,4,5].map(s=>{const f=(o.rot||27)*e;x.font=`800 ${f}px ${FU}`;const an=x.measureText(PARTES[s].n).width+f*1.3,q=self.etiqueta(s,o.me),X=Math.max(an/2+10,Math.min(o.w-an/2-10,q[0]));return[X-an/2-3,q[1]-f*.95,X+an/2+3,q[1]+f*.95]});N=W.filter(w=>w.p>=0).map(w=>{const a0=(w.p*60)*Math.PI/180-Math.PI/2;let b=null;const fs=(w.k?25:0)*e*(o.letra||1);x.font=`700 ${fs||10}px ${FU}`;const an=w.k?x.measureText(w.li).width+18*e:8,al=w.k?fs*1.5:8;
   for(let k=0;k<90;k++){const a=a0+(r()-.5)*(w.k?.86:1.0),q=R*(.27+.6*Math.sqrt(r())),X=cx+Math.cos(a)*q,Y=cy+Math.sin(a)*q;if(X-an/2<14||X+an/2>o.w-14)continue;const c=[X-an/2,Y-al/2,X+an/2,Y+al/2];if(!cj.some(d=>c[0]<d[2]+5&&c[2]>d[0]-5&&c[1]<d[3]+5&&c[3]>d[1]-5)||(!w.k&&k>20)){b=[X,Y];if(w.k)cj.push(c);break}}
   const kk=!!b&&w.k;if(!b){const a=a0+(r()-.5)*.9,q=R*(.3+.5*r());b=[cx+Math.cos(a)*q,cy+Math.sin(a)*q]}
   const pe=[];for(let k=0;k<(kk?13:6);k++){const s=w.p*8+Math.floor(r()*8),j=1+Math.floor(r()*14);pe.push([s,j])}
   return Object.assign(w,{x:b[0],y:b[1],an,al,fs,rot:kk,pe,g:r()*6.3})});return N},
 pinta(x,t,st){
  const g=st.golpes||[],mov=(r,a)=>{let d=0;for(const q of g){const u=t-q;if(u>0&&u<1.4)d+=Math.sin(u*26-r*.028/e)*Math.exp(-u*4.2)*7*e*Math.min(1,r/(90*e))}return d+Math.sin(t*1.1+a*3+r*.01)*1.6*e};
  const pt=(i,j)=>{const q=J[(i+NS)%NS][Math.min(j,NR-1)],r=q.r+mov(q.r,q.a);return[cx+Math.cos(q.a)*r,cy+Math.sin(q.a)*r]};
  const G=[];for(let i=0;i<NS;i++){G.push([]);for(let j=0;j<NR;j++)G[i].push(pt(i,j))}
  const tot=[0,0,0,0,0,0],ya=[0,0,0,0,0,0];for(const n of N){tot[n.p]++;ya[n.p]+=out((t-n.T)/.35)}
  const niv=tot.map((v,s)=>v?Math.min(1,.28*Math.min(1,ya[s])+.72*ya[s]/v)*(st.apaga==null?1:st.apaga):0),fz=st.fuerza==null?1:st.fuerza;
  x.save();x.lineCap='round';
  for(const[X,Y,q,f,d]of polvo){x.fillStyle=`rgba(255,220,200,${(.10+.14*Math.sin(t*1.3+f))*d})`;x.beginPath();x.arc((X+t*5*d)%o.w,Y,q*e,0,7);x.fill()}
  x.globalCompositeOperation='lighter';
  // tela base
  for(let i=0;i<NS;i++){const s=sec(i),v=niv[s],c=PARTES[s].c;
   for(let j=0;j<NR-1;j++){const f=Math.max(0,1-J[i][j].r/(R*3.1));x.lineWidth=(i%4?1:1.7)*e;x.strokeStyle=v>.01&&j<17?rg(c,(.10+.5*v)*f):`rgba(255,196,206,${.27*f})`;x.beginPath();x.moveTo(...G[i][j]);x.lineTo(...G[i][j+1]);x.stroke()}
   for(let j=1;j<NR;j++){const f=Math.max(0,1-J[i][j].r/(R*3.1)),A=G[i][j],B=G[(i+1)%NS][j],on=v>.01&&j<17&&sec(i+1)===s,M=[(A[0]+B[0])/2,(A[1]+B[1])/2],h=.955;x.beginPath();x.moveTo(...A);x.quadraticCurveTo(cx+(M[0]-cx)*h,cy+(M[1]-cy)*h,...B);if(on){x.lineWidth=4.5*e;x.strokeStyle=rg(c,.09*v*f);x.stroke()}x.lineWidth=1.15*e;x.strokeStyle=on?rg(c,(.14+.62*v)*f):`rgba(255,196,206,${.30*f})`;x.stroke()}}
  for(const[s,i,j,i2,j2,d]of PE){const v=cl(niv[s]*1.15-d*.9);if(v<=0)continue;const A=G[i][j],B=G[i2][j2];x.lineWidth=.9*e;x.strokeStyle=rg(PARTES[s].c,.34*v);x.beginPath();x.moveTo(...A);x.quadraticCurveTo((A[0]+B[0])/2+(d-.5)*40*e,(A[1]+B[1])/2+(d-.5)*26*e,...B);x.stroke()}
  const S=st.pos(t);
  // hilos de cada palabra
  for(const n of N){const u=(t-n.T+.34)/.34;if(u<=0)continue;const c=PARTES[n.p].c,v=st.apaga==null?1:st.apaga;
   const o0=st.origen?st.origen(n):[cx,cy],k=io(u),X=o0[0]+(n.x-o0[0])*k,Y=o0[1]+(n.y-o0[1])*k-Math.sin(k*Math.PI)*40*e;n.px=X;n.py=Y;n.u=u;
   if(u<1.9){const a=cl(u*4)*(1-cl((u-1)/.9));x.lineWidth=7*e;x.strokeStyle=rg(c,.16*a);x.beginPath();x.moveTo(...S);x.quadraticCurveTo((S[0]+X)/2+30*e*Math.sin(n.g),(S[1]+Y)/2+34*e,X,Y);x.stroke();x.lineWidth=2.4*e;x.strokeStyle=rg(c,.95*a);x.stroke()}
   if(u>1){const w=out((u-1)/1.4)*v;for(const[i,j]of n.pe){const q=G[i][j];x.lineWidth=1.1*e;x.strokeStyle=rg(c,.42*w);x.beginPath();x.moveTo(X,Y);x.quadraticCurveTo((X+q[0])/2,(Y+q[1])/2+12*e,X+(q[0]-X)*w,Y+(q[1]-Y)*w);x.stroke()}
    x.fillStyle=rg(c,.9*v);x.beginPath();x.arc(X,Y,(n.rot?0:4.2)*e,0,7);x.fill()}}
  x.globalCompositeOperation='source-over';
  if(st.arana!==false&&!st.encima)self.bicho(x,t,st);
  for(const n of N){if(!n.rot||!(n.u>0))continue;const c=PARTES[n.p].c,v=(st.apaga==null?1:st.apaga)*cl(n.u*3),z=1+.35*Math.max(0,1-Math.abs(n.u-1.05)*3);x.save();x.translate(n.px,n.py);x.scale(z,z);x.globalAlpha=v;x.fillStyle=rg(c,1);x.beginPath();x.roundRect(-n.an/2,-n.al/2,n.an,n.al,n.al*.3);x.fill();x.fillStyle='#17070d';x.font=`800 ${n.fs}px ${FU}`;x.textAlign='center';x.textBaseline='middle';x.fillText(n.li,0,n.fs*.04);x.restore()}
  if(st.encima)self.bicho(x,t,st);x.restore();return niv},
 // rótulos de las seis zonas: lleno si hay hilo, hueco si falta
 etiquetas(x,niv,m,al){for(let s=0;s<6;s++){const c=PARTES[s].c,v=cl(niv[s]*3),q=self.etiqueta(s,m||o.me),f=(o.rot||27)*e;x.save();x.globalAlpha=al==null?1:al;x.font=`800 ${f}px ${FU}`;const an=x.measureText(PARTES[s].n).width+f*1.3,al2=f*1.75,tm=x.getTransform(),lo=Math.max(0,-tm.e/tm.a),hi=Math.min(o.w,(x.canvas.width-tm.e)/tm.a),X=Math.max(lo+an/2+10,Math.min(hi-an/2-10,q[0]));x.translate(X,q[1]);x.fillStyle='#17070d';x.beginPath();x.roundRect(-an/2,-al2/2,an,al2,al2/2);x.fill();if(v>0){x.globalAlpha*=v;x.fillStyle=rg(c,1);x.fill();x.globalAlpha=al==null?1:al}else{x.setLineDash([7*e,6*e])}x.lineWidth=2.4*e;x.strokeStyle=v>0?rg(c,1):'rgba(255,214,220,.5)';x.stroke();x.fillStyle=v>.5?'#17070d':'rgba(255,224,226,.78)';x.textAlign='center';x.textBaseline='middle';x.fillText(PARTES[s].n,0,f*.05);x.restore()}},
 // la araña: ocho patas que pisan de verdad (cada pie se queda quieto hasta su siguiente paso)
 bicho(x,t,st){const p=st.pos,z=(st.tam||1)*e,P=.2,S=p(t),d=[p(t+.04)[0]-p(t-.04)[0],p(t+.04)[1]-p(t-.04)[1]],ve=Math.hypot(...d);
  const TR='#0d0508';x.save();x.lineCap='round';x.lineJoin='round';
  const sg=x.createRadialGradient(S[0],S[1]+4*z,10*z,S[0],S[1],150*z);sg.addColorStop(0,'rgba(8,2,5,.86)');sg.addColorStop(1,'rgba(8,2,5,0)');x.fillStyle=sg;x.beginPath();x.arc(S[0],S[1],150*z,0,7);x.fill();
  for(let i=0;i<8;i++){const la=i<4?-1:1,q=i%4,an=[-1.02,-.36,.3,.98][q],off=[la*Math.cos(an)*128*z*[1,1.08,1.08,1][q],Math.sin(an)*138*z],fa=((q%2)^(la>0?1:0))*.5,ci=t/P+fa,k=Math.floor(ci),u=io((ci-k)/.62);
   const F=n=>{const c=p((n-fa+.5)*P);return[c[0]+off[0],c[1]+off[1]]},A=F(k-1),B=F(k),qu=ve<.4*z,li=Math.sin(cl((ci-k)/.62)*Math.PI)*(qu?0:16*z),fx=A[0]+(B[0]-A[0])*u,fy=A[1]+(B[1]-A[1])*u-li,hx=S[0]+la*24*z,hy=S[1]+(-10+q*9)*z;
   const mx=(hx+fx)/2+la*24*z,my=(hy+fy)/2-(q<2?46:20)*z-li*.6;
   for(const[w,c]of[[13,'rgba(255,79,135,.32)'],[8.5,'#ffd9c7'],[5.6,'#3a1624']]){x.lineWidth=w*z;x.strokeStyle=c;x.beginPath();x.moveTo(hx,hy);x.quadraticCurveTo(hx+(mx-hx)*.5,my-4*z,mx,my);x.quadraticCurveTo(mx+(fx-mx)*.35+la*8*z,my+(fy-my)*.35,fx,fy);x.stroke()}
   x.fillStyle='#ffd9c7';x.beginPath();x.arc(fx,fy,4.4*z,0,7);x.fill()}
  // abdomen y cabeza con capucha: aro granate, cara negra y los mismos ojos del muñeco
  const br=1+Math.sin(t*5)*.02;
  let gr=x.createRadialGradient(S[0]-12*z,S[1]-58*z,4*z,S[0],S[1]-40*z,48*z);gr.addColorStop(0,'#6b5560');gr.addColorStop(.5,'#33262c');gr.addColorStop(1,'#160b10');x.fillStyle=gr;x.strokeStyle='#ffd9c7';x.lineWidth=2.6*z;x.beginPath();x.ellipse(S[0],S[1]-40*z,38*z*br,44*z*br,0,0,7);x.fill();x.stroke();
  x.fillStyle='#d9a935';x.beginPath();for(const k of[-1,1]){x.moveTo(S[0],S[1]-40*z);x.lineTo(S[0]+k*13*z,S[1]-58*z);x.lineTo(S[0]-k*13*z,S[1]-58*z);x.closePath();x.moveTo(S[0],S[1]-40*z);x.lineTo(S[0]+13*z,S[1]-40*z-k*-18*z);x.lineTo(S[0]-13*z,S[1]-40*z-k*-18*z);x.closePath()}x.fill();
  gr=x.createRadialGradient(S[0]-14*z,S[1]-6*z,4*z,S[0],S[1]+12*z,52*z);gr.addColorStop(0,'#5a4850');gr.addColorStop(1,'#1c1216');x.fillStyle=gr;x.strokeStyle='#ffd9c7';x.lineWidth=2.6*z;x.beginPath();x.ellipse(S[0],S[1]+12*z,42*z,38*z,0,0,7);x.fill();x.stroke();
  x.fillStyle='#060305';x.strokeStyle='#c2245f';x.lineWidth=8*z;x.beginPath();x.ellipse(S[0],S[1]+15*z,28*z,25*z,0,0,7);x.fill();x.stroke();
  const m=st.mira?st.mira(t):[0,0],bl=((t+.4)%2.7)<.13?.12:1;x.fillStyle='#fff1d6';for(const k of[-1,1]){x.beginPath();x.ellipse(S[0]+k*10*z+m[0]*6*z,S[1]+15*z+m[1]*5*z,4.6*z,8.6*z*bl,0,0,7);x.fill()}
  x.restore()}
 };return self}
// camino de la araña: puntos con la hora de llegada y lo que tarda en ir
const camino=w=>t=>{let i=0;while(i+1<w.length&&t>=w[i+1].t-(w[i+1].d||.5))i++;const B=w[i],A=w[Math.max(0,i-1)],u=i?io((t-B.t+(B.d||.5))/(B.d||.5)):1,a=B.g||0;return[A.x+(B.x-A.x)*u+Math.sin(t*1.7)*5+Math.cos(t*2.2)*a,A.y+(B.y-A.y)*u+Math.cos(t*1.3)*5+Math.sin(t*2.2)*a]};
window.Arana={camino,PARTES,analiza,Tela,io,out,cl,rg};
})();

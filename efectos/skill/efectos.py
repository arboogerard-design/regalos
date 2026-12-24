# efectos.py · un clip, seis montajes. Uso: python efectos.py clip.mp4 cristal|cartel|neon|lista|pegatina|tiempo|todos [--textos textos.json] [--color "#FF1E56"] [--dura 6]
# Necesita: pip install opencv-python pillow numpy rembg onnxruntime · y ffmpeg en el PATH. Todo corre en tu ordenador, el clip no se sube a ningún sitio.
import sys,os,json,math,subprocess,argparse
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920;AQ=os.path.dirname(os.path.abspath(__file__))
P=argparse.ArgumentParser();P.add_argument('clip');P.add_argument('efecto');P.add_argument('--textos');P.add_argument('--color',default='#FF1E56');P.add_argument('--dura',type=float,default=6);P.add_argument('--salida');P.add_argument('--foto',type=float)
def F(t,peso=None):
    k=(round(t),)
    if k not in F.c:F.c[k]=ImageFont.truetype(AQ+'/fuentes/titulo.ttf',round(t))
    return F.c[k]
F.c={}
def rgb(h):h=h.lstrip('#');return tuple(int(h[i:i+2],16) for i in(0,2,4))
def sal(x):x=min(max(x,0),1);return 1-(1-x)**4
def muelle(x):
    if x<=0:return 0.
    return 1-math.exp(-7*x)*math.cos(9.5*x) if x<1.6 else 1.
def ff(*a):subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*a],check=True)

class Fotos(list):
    """Los fotogramas se guardan comprimidos: seis segundos caben en 60 MB y no en 1 GB."""
    def mete(s,bgr):s.append(cv2.imencode('.jpg',bgr,[1,96])[1])
    def __getitem__(s,k):return cv2.cvtColor(cv2.imdecode(list.__getitem__(s,k),1),cv2.COLOR_BGR2RGB)
class Clip:
    """Lee el clip en vertical 1080x1920 y recorta a la persona una sola vez (se guarda en <clip>_recorte.npz)."""
    def __init__(s,ruta,dura):
        c=cv2.VideoCapture(ruta);s.fps=c.get(5) or 30;s.ruta=ruta;s.f=Fotos()
        while len(s.f)<dura*s.fps:
            ok,i=c.read()
            if not ok:break
            h,w=i.shape[:2]
            if w/h>W/H:n=int(h*W/H);i=i[:,(w-n)//2:(w+n)//2]
            else:n=int(w*H/W);i=i[(h-n)//2:(h+n)//2]
            s.f.mete(cv2.resize(i,(W,H),interpolation=cv2.INTER_CUBIC if i.shape[0]<H else cv2.INTER_AREA))
        s.n=len(s.f);s.orig=(int(c.get(3)),int(c.get(4)));g=os.path.splitext(ruta)[0]+'_recorte.npz'
        if os.path.exists(g) and np.load(g)['a'].shape[0]>=s.n:s.a=np.load(g)['a']
        else:s.a=s.recorta();np.savez_compressed(g,a=s.a)
        s.audio=s.onda();v=[int(np.argmax((x>140).sum(1)>8))*2 for x in s.a if (x>140).any()];s.cabeza=float(np.median(v)) if v else 300.   # dónde empieza la cabeza: el texto de detrás se coloca solo
    def recorta(s):
        from rembg import new_session,remove
        se=new_session('u2net_human_seg');r=[];ant=None
        for k in range(s.n):
            p=cv2.resize(s.f[k],(W//2,H//2),interpolation=cv2.INTER_AREA);m=np.asarray(remove(Image.fromarray(p),session=se,only_mask=True)).astype('f4')/255
            m=guiado(cv2.cvtColor(p,cv2.COLOR_RGB2GRAY).astype('f4')/255,m,9,1e-4);m=np.clip((m-.12)/.76,0,1)
            ant=m if ant is None else ant*.3+m*.7;r.append((ant*255).astype('u1'))
            if k%12==0:print('recorte',k,'de',s.n,flush=True)
        return np.stack(r)
    def alfa(s,k):return cv2.resize(s.a[k],(W,H),interpolation=cv2.INTER_LINEAR).astype('f4')[...,None]/255
    def onda(s,N=160):
        r=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',s.ruta,'-t',str(s.n/s.fps),'-vn','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout
        x=np.abs(np.frombuffer(r,'<i2').astype('f4'))
        if len(x)<N:return np.full(N,.15)
        v=np.array([t.mean() for t in np.array_split(x,N)]);return .08+.92*v/(v.max()+1e-6)
def guiado(I,p,r,e):
    b=lambda x:cv2.boxFilter(x,-1,(2*r+1,)*2);mi,mp=b(I),b(p);a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e);return b(a)*I+b(mp-a*mi)
def mezcla(b,c,a):return b*(1-a)+c*a
def capa():return Image.new('RGBA',(W,H))
def pon(b,im,x,y,op=1.):
    """Pega una imagen RGBA sobre el fotograma (float) sin salirse."""
    x,y=round(x),round(y);w,h=im.size;x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0 or op<=0:return
    r=np.asarray(im).astype('f4')[y0-y:y1-y,x0-x:x1-x];a=r[...,3:]/255*op;b[y0:y1,x0:x1]=b[y0:y1,x0:x1]*(1-a)+r[...,:3]*a
def arriba(c,f,t):
    """Altura a la que poner un texto para que la cabeza lo pise un poco pero se lea."""
    b=f.getbbox(t);return max(c.cabeza+(b[3]-b[1])*.3-b[3],70-b[1])
def ancho(t,f):return f.getbbox(t)[2]
def cabe(t,mx,t0):
    while t0>20 and ancho(t,F(t0))>mx:t0-=4
    return F(t0)
def redondo(im,r):
    m=Image.new('L',(im.width*2,im.height*2));ImageDraw.Draw(m).rounded_rectangle((0,0,im.width*2-1,im.height*2-1),r*2,fill=255);im=im.convert('RGBA');im.putalpha(m.resize(im.size,Image.LANCZOS));return im
def sombra(w,h,r,d=40,op=120):
    s=Image.new('L',(w+4*d,h+4*d));ImageDraw.Draw(s).rounded_rectangle((2*d,2*d,2*d+w,2*d+h),r,fill=op);s=s.filter(ImageFilter.GaussianBlur(d*.6));o=Image.new('RGBA',s.size);o.putalpha(s);return o

# ---------- 1 · cristal: tarjetas de vidrio con los datos reales del clip, unas detrás de la persona y otras delante
def cristal(c,T,C):
    v=T['cristal'];mini=[redondo(Image.fromarray(c.f[int(q*(c.n-1))]).resize((116,206),Image.LANCZOS),16) for q in(.1,.4,.7)]
    def tarjeta(b,x,y,w,h,k,pinta):
        z=max(k,.01);w2,h2=max(int(w*(.7+.3*z)),8),max(int(h*(.7+.3*z)),8);x+=(w-w2)//2;y+=(h-h2)//2+(1-z)*60;x,y=round(x),round(y);op=min(k*1.6,1)
        pon(b,sombra(w2,h2,46),x-80,y-60,op*.8)
        x0,y0,x1,y1=max(x,0),max(y,0),min(x+w2,W),min(y+h2,H);g=cv2.GaussianBlur(cv2.resize(b[y0:y1,x0:x1],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),7);g=cv2.resize(g,(x1-x0,y1-y0))*.74+58
        im=Image.new('RGB',(w2,h2));im.paste(Image.fromarray(np.clip(g,0,255).astype('u1')),(x0-x,y0-y));im=redondo(im,46);d=ImageDraw.Draw(im);d.rounded_rectangle((1,1,w2-2,h2-2),45,outline=(255,255,255,120),width=2)
        t=Image.new('RGBA',(w,h));pinta(ImageDraw.Draw(t),t);im.alpha_composite(t.resize((w2,h2),Image.LANCZOS) if (w2,h2)!=(w,h) else t);pon(b,im,x,y,op)
    B=(255,255,255,255);S=(255,255,255,190)
    def num(k):
        def p(d,t):d.text((34,16),str(max(1,round(v['numero']*sal(k)))),font=F(170),fill=B);d.text((38,206),v['numero_pie'],font=F(38),fill=S)
        return p
    def sube(k):
        def p(d,t):
            d.text((32,24),v['barra'],font=F(40),fill=B);d.rounded_rectangle((32,96,388,114),9,fill=(255,255,255,70));d.rounded_rectangle((32,96,32+max(18,int(356*k)),114),9,fill=B);d.text((32,130),f'{int(k*c.n)} de {c.n} fotogramas',font=F(30),fill=S)
        return p
    def onda(k):
        def p(d,t):
            d.text((32,24),v['sonido'],font=F(36),fill=B)
            for i in range(30):
                a=c.audio[int(i/30*len(c.audio))]*96+8;d.rounded_rectangle((32+i*12,150-a/2,39+i*12,150+a/2),3,fill=B if i/30<k else (255,255,255,90))
        return p
    def fotos(k):
        def p(d,t):
            for i,m in enumerate(mini):t.alpha_composite(m,(28+i*130,28))
        return p
    def pie(k):
        def p(d,t):f=F(46);w=ancho(v['pie'],f);d.text(((560-w)/2,20),v['pie'],font=f,fill=B)
        return p
    def g(k):
        t=k/c.fps;q=k/max(c.n-1,1);f=c.f[k].astype('f4');b=f.copy();m=lambda i:muelle(t*1.7-i*.12);o=lambda i:math.sin(t*2+i)*7
        tarjeta(b,50,250+o(0),340,280,m(0),num(t*1.6));tarjeta(b,612,300+o(1),420,190,m(1),sube(min(t/1.1,1)));tarjeta(b,40,600+o(2),420,234,m(2),fotos(q));tarjeta(b,640,640+o(3),420,220,m(3),onda(q))
        b=mezcla(b,f,c.alfa(k));tarjeta(b,260,1600,560,96,m(4),pie(q));return b
    return g
# ---------- 2 · cartel: persona en blanco y negro, disco de color y frase enorme que pasa por detrás
def cartel(c,T,C):
    fr=T['cartel'];yy,xx=np.mgrid[0:H,0:W].astype('f4');dist=np.sqrt((xx-540)**2+(yy-900)**2)
    disco=np.clip((470-dist)/2,0,1)[...,None];halo=np.exp(-np.clip(dist-470,0,None)/210)[...,None]*.55
    def g(k):
        t=k/c.fps;C2=np.array(C,'f4');z=sal(t*1.8);b=np.zeros((H,W,3),'f4')+[12,8,11];b+=C2*halo*z;b=mezcla(b,C2*(1.05-.25*(yy[...,None]/H)),np.clip((470*z-dist)/2,0,1)[...,None])
        def linea(l,y,e,col,lado):
            f=cabe(l,960,300);h=f.getbbox(l)[3];im=Image.new('RGBA',(W,h+20));ImageDraw.Draw(im).text(((W-ancho(l,f))//2,0),l,font=f,fill=col)
            if e>0:pon(b,im,(1-e)*900*lado,y)
            return h
        linea(fr[0],arriba(c,cabe(fr[0],960,300),fr[0]),muelle(t*1.9-.15),(255,255,255),1)
        a=c.alfa(k);l=cv2.cvtColor(c.f[k],cv2.COLOR_RGB2GRAY).astype('f4')/255;l=np.clip((l-.08)*1.32,0,1)**.92;p=(l*255)[...,None].repeat(3,2);b=mezcla(b,p,a);b[1000:]*=1-.55*np.clip(np.arange(H-1000)/420,0,1)[:,None,None]*sal(t*2-.4);y=1010
        for i,l in enumerate(fr[1:3]):y+=linea(l,y,muelle(t*1.9-.45-i*.22),(255,255,255) if i==0 else (255,205,46),-1 if i==0 else 1)-14
        n=T['nombre'];f=F(50);w=ancho(n,f)+64;e=sal(t*2-.7);im=Image.new('RGBA',(w,92),C+(255,));ImageDraw.Draw(im).text((32,16),n,font=f,fill='white');pon(b,im,60-(1-e)*700,1490)
        f=F(34);im=Image.new('RGBA',(ancho(T['firma'],f)+44,64),(255,255,255,255));ImageDraw.Draw(im).text((22,11),T['firma'],font=f,fill=(16,8,12));pon(b,im,60-(1-sal(t*2-.9))*700,1582);return b
    return g
# ---------- 3 · neon: apaga el local y enciende un rótulo detrás de la cabeza que ilumina a la persona
def neon(c,T,C):
    w=T['neon'];f=cabe(w,960,330);bx=f.getbbox(w);im=Image.new('L',(W,H));ImageDraw.Draw(im).text(((W-bx[2]-bx[0])//2,T['neon_y'] if T.get('neon_y') else arriba(c,f,w)),w,font=f,fill=0,stroke_width=7,stroke_fill=255)
    tubo=np.asarray(im).astype('f4')/255;ch=cv2.resize(tubo,(W//4,H//4),interpolation=cv2.INTER_AREA);g1=cv2.resize(cv2.GaussianBlur(ch,(0,0),5),(W,H));g2=cv2.resize(cv2.GaussianBlur(ch,(0,0),34),(W,H));g3=cv2.resize(cv2.GaussianBlur(ch,(0,0),90),(W,H));C2=np.array(C,'f4')
    def luz(t):
        for a,b,v in((0,.12,0),(.12,.18,1),(.18,.26,.1),(.26,.32,.9),(.32,.4,.2)):
            if a<=t<b:return v
        return .96+.04*math.sin(t*37)
    def g(k):
        t=k/c.fps;L=luz(t);f0=c.f[k].astype('f4');q=sal(t*3);s=cv2.resize(cv2.GaussianBlur(cv2.resize(f0,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),4),(W,H));b=mezcla(f0,s*np.array([.17,.15,.2]),q)
        b+=C2*(g3*2.6+g2*1.5)[...,None]*L;b+=C2*np.clip(g1*1.5,0,1)[...,None]*L;n=cv2.GaussianBlur(tubo,(0,0),1.2)[...,None];b=mezcla(b,C2*.35*(1-L)+np.array([255,236,240])*L,n*q)
        a=c.alfa(k);p=f0*(1-q*np.array([.5,.56,.44]));bor=np.clip(a-cv2.GaussianBlur(a[...,0],(0,0),16)[...,None],0,1);yy=np.linspace(1.15,.15,H)[:,None,None];p=p+C2*(bor*1.5+.13)*yy*L*q;return mezcla(b,p,a)
    return g
# ---------- 4 · lista: tarjeta oscura con los pasos que se van marcando
def lista(c,T,C):
    it=T['lista'];n=len(it);P1=88;h=150+n*P1
    def g(k):
        t=k/c.fps;b=c.f[k].astype('f4');b*=1-.12*sal(t*2);e=muelle(t*1.8);y=1640-h+(1-e)*900;x=70;w=940
        pon(b,sombra(w,h,54,46,170),x-92,y-70);im=Image.new('RGBA',(w,h),(18,15,19,238));im=redondo(im,54);d=ImageDraw.Draw(im);d.rounded_rectangle((1,1,w-2,h-2),53,outline=(255,255,255,40),width=2)
        av=(t-.28)*n/min(1.25,c.n/c.fps*.6);he=int(min(max(av,0),n));d.ellipse((48,54,82,88),fill=C+(255,));d.text((104,38),T['lista_titulo'],font=F(52),fill='white');s=f'{he} de {n}';d.text((w-48-ancho(s,F(38)),50),s,font=F(38),fill=(255,255,255,140))
        for i,l in enumerate(it):
            u=min(max(av-i,0),1);yy=122+i*P1;r=31+6*math.sin(min(u,1)*math.pi)*(u<1)
            if u>0:
                d.ellipse((79-r,yy+31-r,79+r,yy+31+r),fill=(46,204,113,255));p=[(64,yy+32),(75,yy+43),(95,yy+20)];q=min(u*2.2,1);d.line(p[:2] if q<.5 else p,fill='white',width=7,joint='curve')
            else:d.ellipse((50,yy+2,108,yy+60),outline=(255,255,255,110),width=4)
            d.text((136,yy+3),l,font=cabe(l,w-190,46),fill='white' if u>0 else (255,255,255,130))
        pon(b,im,x,y);return b
    return g
# ---------- 5 · pegatina: recorte con borde blanco, a saltos, sobre papel de color
def pegatina(c,T,C):
    pal=[C,(255,205,46),(37,99,235),(16,163,112)];px=T['pegatina'];g8=np.random.default_rng(3).normal(0,5,(H//2,W//2)).astype('f4');gr=cv2.resize(g8,(W,H))[...,None]
    yy,xx=np.mgrid[0:H,0:W];tr=((xx%26-13)**2+(yy%26-13)**2)
    def g(k):
        t=k/c.fps;p8=int(t*9);k2=min(int(p8/9*c.fps),c.n-1);i=int(t/.42)%len(pal);col=np.array(pal[i],'f4');b=np.zeros((H,W,3),'f4')+col;pt=(tr<(np.clip((yy-900)/1020,0,1)*150));b[pt]*=.84
        l=px[i%len(px)];f=cabe(l,1000,430);im=Image.new('RGBA',(W,620));ImageDraw.Draw(im).text(((W-ancho(l,f))//2,20),l,font=f,fill=(255,255,255) if i!=1 else (20,14,18));im=im.rotate(-3 if p8%2 else -2,resample=Image.BICUBIC);pon(b,im,0,arriba(c,f,l)-20)
        a=(c.alfa(k2)[...,0]>.5).astype('u1');bo=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(43,43)));bo=cv2.GaussianBlur(bo.astype('f4'),(0,0),2.2)
        an=(1.6 if p8%2 else -1.4);M=cv2.getRotationMatrix2D((540,1300),an,.97+.02*(p8%3==0));M[:,2]+=[(p8*37%17)-8,(p8*53%13)-2];wp=lambda x:cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        so=cv2.GaussianBlur(np.roll(wp(bo),(18,16),(0,1)),(0,0),14)[...,None];b*=1-.42*so;b=mezcla(b,np.full(3,252,'f4'),np.clip(wp(bo)*1.6-.3,0,1)[...,None]);fo=np.clip((c.f[k2].astype('f4')-128)*1.12+134,0,255);b=mezcla(b,wp(fo),np.clip(wp(cv2.GaussianBlur(a.astype('f4'),(0,0),1.3))*1.5-.25,0,1)[...,None])
        return b+gr
    return g
# ---------- 6 · tiempo: arriba la mesa de montaje con tus fotogramas y tu sonido, abajo el clip
def tiempo(c,T,C):
    N=9;m=[Image.fromarray(c.f[int(i/(N-1)*(c.n-1))]).resize((100,178),Image.LANCZOS).crop((0,20,100,150)) for i in range(N)];ab=int(H*.46)
    def g(k):
        t=k/c.fps;q=k/max(c.n-1,1);b=np.zeros((H,W,3),'f4')+[14,12,16];e=muelle(t*1.6)
        cl=Image.fromarray(c.f[k]).crop((0,300,W,300+H-ab-40)).resize((1000,int(1000*(H-ab-40)/W)),Image.LANCZOS);pon(b,redondo(cl,60),40,ab+20+(1-e)*500)
        p=Image.new('RGBA',(1000,560),(26,22,30,255));p=redondo(p,48);d=ImageDraw.Draw(p)
        for i,cc in enumerate(((255,95,87),(254,188,46),(40,200,64))):d.ellipse((38+i*38,34,60+i*38,56),fill=cc)
        d.text((180,26),T['tiempo_fichero'],font=F(32),fill=(255,255,255,160));s=f'{t:04.1f} s';d.text((960-ancho(s,F(34)),25),s,font=F(34),fill='white')
        X0,X1=44,956;ve=sal(t*1.5)
        for i,x in enumerate(m):
            if i/N<ve:p.paste(x,(X0+i*102,92))
        d.rounded_rectangle((X0-3,89,X0+N*102+1,225),10,outline=(255,205,46),width=5)
        for j,(l,y,cc) in enumerate(((T['tiempo_pistas'][0],250,C),(T['tiempo_pistas'][1],330,(124,58,237)))):
            for i,(a0,a1) in enumerate((((0,.3),(.33,.62),(.66,1)),((.08,.5),(.55,.94)))[j]):
                z=sal(t*2-.3-i*.18-j*.1);x0=X0+(X1-X0)*a0;x1=x0+(X1-X0)*(a1-a0)*z
                if z>.05:
                    d.rounded_rectangle((x0,y,max(x1,x0+14),y+62),14,fill=cc+(255,))
                    if z>.9:d.text((x0+18,y+13),l,font=F(29),fill='white')
        for i,a in enumerate(c.audio):
            if i/len(c.audio)<ve:x=X0+i*(X1-X0)/len(c.audio);h=a*78;d.rectangle((x,462-h/2,x+3,462+h/2),fill=(46,204,113) if i/len(c.audio)<q else (46,204,113,110))
        x=X0+(X1-X0)*q;d.rectangle((x-2,74,x+2,520),fill='white');d.polygon([(x-14,66),(x+14,66),(x,88)],fill='white')
        pon(b,sombra(1000,560,48),-52,204);pon(b,p,40,286);l=T['tiempo_titulo'];f=cabe(l,980,88);im=Image.new('RGBA',(W,130));ImageDraw.Draw(im).text(((W-ancho(l,f))//2,4),l,font=f,fill='white');pon(b,im,0,164+(1-e)*-200);return b
    return g
EF=dict(cristal=cristal,cartel=cartel,neon=neon,lista=lista,pegatina=pegatina,tiempo=tiempo)
if __name__=='__main__':
    A=P.parse_args();T=json.load(open(AQ+'/textos.json',encoding='utf-8'))
    if A.textos:T.update(json.load(open(A.textos,encoding='utf-8')))
    cuales=list(EF) if A.efecto=='todos' else [A.efecto]
    if any(x not in EF for x in cuales):sys.exit('Efectos: '+', '.join(EF))
    c=Clip(A.clip,A.dura);print(f'{c.n} fotogramas a {c.fps:g} por segundo')
    for x in cuales:
        g=EF[x](c,T,rgb(A.color));sa=A.salida or f'{os.path.splitext(A.clip)[0]}_{x}.mp4'
        if A.foto is not None:Image.fromarray(np.clip(g(min(int(A.foto*c.fps),c.n-1)),0,255).astype('u1')).save(os.path.splitext(sa)[0]+'.jpg',quality=92);print(x,'foto');continue
        p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',f'{c.fps:g}','-i','-','-i',A.clip,'-map','0:v','-map','1:a?','-shortest','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-movflags','+faststart',sa],stdin=subprocess.PIPE)
        for k in range(c.n):p.stdin.write(np.clip(g(k),0,255).astype('u1').tobytes())
        p.stdin.close();p.wait();print('hecho',sa,flush=True)

"""ODDVERSE V3 -- motion graphics 30fps + Kokoro-ONNX neural voice, verified 48kHz AAC audio.
Video images are drawn procedurally; narration is synthetic. No scraped clips.
No credentials or upload access. Run with Python 3.11/3.12, Pillow, Numpy, Soundfile,
kokoro-onnx, FFmpeg. --teste uses espeak as voice mock-up ONLY.
"""
from __future__ import annotations
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from functools import lru_cache
from typing import Sequence
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parent.parent
C={'white':(245,249,255),'muted':(154,180,209),'cyan':(69,231,244),'orange':(255,174,67),'pink':(255,83,123),'dark':(5,10,28),'blue':(15,29,70)}
FONT_BOLD=[ROOT/'identidade'/'font_inter_bold.ttf',Path('C:/Windows/Fonts/arialbd.ttf'),Path('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]
FONT_REG=[Path('C:/Windows/Fonts/arial.ttf'),Path('/usr/share/fonts/opentype/inter/Inter-Regular.otf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]

@lru_cache(256)
def F(sz:int,bold=True):
    for p in (FONT_BOLD if bold else FONT_REG):
        if p.is_file(): return ImageFont.truetype(str(p), max(8, int(sz)))
    return ImageFont.load_default()

def command(args):
    p=subprocess.run([str(x) for x in args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    if p.returncode: raise RuntimeError(' '.join(map(str,args[:5]))+'\n'+p.stderr[-1500:])
    return p

def models():
    md=ROOT/'modelos';md.mkdir(exist_ok=True)
    model=md/'kokoro-v1.0.int8.onnx'; voices=md/'voices-v1.0.bin'
    base='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/'
    import requests
    for path in (model,voices):
        if path.exists() and path.stat().st_size>100_000:continue
        print('Baixando modelo neural:',path.name,flush=True)
        tmp=path.with_name(path.name+'.part')
        try:
            with requests.get(base+path.name,stream=True,timeout=(20,120)) as response:
                response.raise_for_status()
                with tmp.open('wb') as f:
                    total=0
                    for block in response.iter_content(chunk_size=1048576):
                        if block:
                            f.write(block); total+=len(block)
                            if total % (15*1048576)<1048576: print(f'  {total//1048576} MB',flush=True)
            if total<100_000:raise RuntimeError('download incompleto')
            tmp.replace(path)
        except Exception as exc:
            raise RuntimeError(f'Nao foi possivel baixar {path.name}. Confira a internet, ou baixe manualmente da pagina de releases do kokoro-onnx. Detalhes: {exc}')
    return model,voices

def narrate(segments, voice, teste=False):
    wavs=[];dur=[];sr=24000
    if not teste:
        if sys.platform=='win32' and not os.environ.get('PHONEMIZER_ESPEAK_LIBRARY'):
            for d in (r'C:\Program Files\eSpeak NG', r'C:\Program Files (x86)\eSpeak NG'):
                dll=Path(d)/'libespeak-ng.dll'
                if dll.exists():
                    os.environ['PHONEMIZER_ESPEAK_LIBRARY']=str(dll)
                    os.environ['ESPEAK_DATA_PATH']=d
                    break
        from kokoro_onnx import Kokoro
        model,voices=models()
        tts=Kokoro(str(model),str(voices))
    elif not shutil.which('espeak'):
        raise RuntimeError('Teste com voz provisoria requer espeak. Use Windows com voz Kokoro ou instale espeak.')
    for j,item in enumerate(segments):
        text=item['narration'].strip()
        if teste:
            with tempfile.TemporaryDirectory() as td:
                fl=Path(td)/'test.wav'
                command(['espeak','-v','en-us','-s','172','-p','42','-w',fl,text])
                audio,samplerate=sf.read(str(fl),dtype='float32')
                if audio.ndim>1:audio=audio.mean(axis=1)
                from scipy.signal import resample_poly
                from math import gcd
                g=gcd(samplerate,sr);audio=resample_poly(audio,sr//g,samplerate//g)
        else:
            audio,samplerate=tts.create(text,voice=voice,speed=0.98,lang='en-us')
            audio=np.asarray(audio,dtype=np.float32).reshape(-1)
            if sr!=samplerate:
                from scipy.signal import resample_poly
                from math import gcd
                g=gcd(samplerate,sr); audio=resample_poly(audio,sr//g,samplerate//g)
        if len(audio)==0 or np.sqrt(np.mean(audio.astype(np.float64)**2)) < 0.002:
            raise RuntimeError('FALHA DE AUDIO: voz vazia ou silenciosa na cena '+str(j+1)+'. Nada sera publicado.')
        # Fade edges to avoid clicks and add deliberate pause at the end.
        f=min(int(.015*sr),len(audio)//3)
        audio[:f]*=np.linspace(0,1,f);audio[-f:]*=np.linspace(1,0,f)
        gap=np.zeros(int(sr*0.19),np.float32)
        wavs.append(np.r_[audio,gap]);dur.append((len(audio)+len(gap))/sr)
        print(f'  AUDIO {j+1}/{len(segments)} {len(audio)/sr:.2f}s',flush=True)
    narration=np.concatenate(wavs)
    if np.sqrt(np.mean(narration.astype(np.float64)**2)) < .003:
        raise RuntimeError('Narracao ficou silenciosa; render interrompido.')
    return narration,sr,dur

def make_music(seconds,sr=24000):
    # Instrumental bed 100% synthesized here; no preexisting song or sound samples.
    n=int(seconds*sr);t=np.arange(n,dtype=np.float32)/sr
    bed=np.zeros(n,np.float32)
    for hz in (55,82.41,110,164.82):
        bed+=np.sin(2*np.pi*hz*t+.22*np.sin(2*np.pi*.09*t))*.007
    flutter=(.75+.25*np.sin(2*np.pi*.16*t))
    bed*=flutter/4
    for pt in np.arange(.5,seconds,2.7):
        ix=int(pt*sr);length=min(int(.38*sr),n-ix)
        if length>0:
            v=np.arange(length,dtype=np.float32)/sr
            bed[ix:ix+length]+=(.009*np.sin(2*np.pi*(660*v+100*v*v))*np.exp(-11*v)).astype(np.float32)
    fade=np.clip(np.minimum(t/0.6,(seconds-t)/0.65),0,1)
    return bed*fade


def noise2(a,b):
    return (np.sin(a*1.75+b*2.1)+.55*np.sin(a*3.4-b*4.5)+.3*np.sin(a*8.1+b*7.1)) / 1.85

@lru_cache(64)
def globe(r:int,rot_index:int,shock=False):
    # Stylized computer-generated planet. No stock photo or borrowed map imagery.
    yy,xx=np.mgrid[-r:r,-r:r].astype(np.float32)
    nx=(xx+.5)/r;ny=(yy+.5)/r; rr=nx**2+ny**2;inside=rr<=1
    nz=np.sqrt(np.maximum(1-rr,0))
    lon=np.arctan2(nx,nz)+(rot_index*math.pi/52)
    lat=np.arcsin(np.clip(ny,-1,1))
    shapes=noise2(lon,lat)
    shapes+= .15*np.sin(4*lon+2*lat)
    land=shapes>.20
    cloud=np.sin(17*lon-3*lat)+.6*np.sin(27*lon+13*lat) > 1.23
    light=np.clip(.25+.8*(.55*nz-.55*nx-.28*ny),.17,1)
    px=np.zeros((2*r,2*r,4),dtype=np.uint8)
    ocean=np.stack([19+17*nz,100+45*nz,160+58*nz],axis=-1)
    ground=np.stack([20+75*nz,115+54*nz,79+85*nz],axis=-1)
    base=np.where(land[...,None],ground,ocean)*light[...,None]
    if shock:base=np.where(land[...,None],np.array([230,80,54]),np.array([15,93,146]))*light[...,None]
    base=np.where(cloud[...,None],base*.63+np.array([190,220,245])*.37,base)
    px[:,:,:3]=np.uint8(np.clip(base,0,255));px[:,:,3]=inside.astype(np.uint8)*255
    img=Image.fromarray(px,'RGBA')
    return img

@lru_cache(16)
def background(w,h,seed=8):
    y,x=np.mgrid[0:h,0:w]
    b=np.zeros((h,w,3),np.uint8)
    b[:,:,0]=np.clip(6+8*y/h+5*x/w,0,255)
    b[:,:,1]=np.clip(9+15*y/h+8*x/w,0,255)
    b[:,:,2]=np.clip(28+25*y/h+9*x/w,0,255)
    im=Image.fromarray(b,'RGB').convert('RGBA')
    d=ImageDraw.Draw(im,'RGBA');rng=np.random.default_rng(seed)
    for z in range(120):
        xx=int(rng.integers(0,w)); yy=int(rng.integers(0,h))
        rad=int(rng.choice([1,1,1,2]))
        d.ellipse((xx,yy,xx+rad,yy+rad),fill=(190,217,255,int(rng.integers(35,140))))
    for g in range(0,h,int(w*.16)):
        d.line((0,g,w,g),fill=(63,154,188,18),width=1)
    return im

def rounded_text(d,x,y,text,size,color,anchor='mm',bold=True,stroke=0):
    d.text((int(x),int(y)),text,font=F(size,bold),fill=color,anchor=anchor,stroke_width=stroke,stroke_fill=(7,12,24))

def fit_text(d,text,w,maxsize):
    sz=maxsize
    while sz>=15:
        bbox=d.textbbox((0,0),text,font=F(sz))
        if bbox[2]-bbox[0]<w:return sz
        sz-=2
    return sz

def rounded_rect(d,box,fill,rad=20,outline=None,width=2):
    d.rounded_rectangle(tuple(map(int,box)),radius=int(rad),fill=fill,outline=outline,width=width)


def waveform(d,w,h,t,alpha=90):
    # Decorative orbit traces and velocity lines, individual frames vary.
    for i in range(8):
        yy=int(h*.28+i*18+math.sin(t*2+i)*8)
        xstart=int(((i*.17+t*.17)%1)*w)
        d.line((xstart, yy,xstart+int(w*.18),yy),fill=(73,227,247,alpha),width=max(1,w//260))


def main_scene(draw,canvas,w,h,t,kind,idx,nseg,sec,spin=True):
    sx=w/720;sy=h/1280;u=sx
    cx=int(w*.5); cy=int(h*.47)
    if kind in ('earth','freeze','wind','water','outro','latitude','gravity','restart','next'):
        r=int(w*.355)
        rot=int((t*21+idx*8)%(104)) if kind!='freeze' else 9
        shock=kind=='freeze'
        planet=globe(r,rot,shock)
        center=(cx-r,int(h*.46)-r)
        # glow and shadow behind the planet
        g=Image.new('RGBA',(w,h));gd=ImageDraw.Draw(g,'RGBA')
        gd.ellipse((center[0]-18*u,center[1]-18*u,center[0]+2*r+18*u,center[1]+2*r+18*u),fill=(12,168,220,32))
        g=g.filter(ImageFilter.GaussianBlur(max(8,int(28*u))))
        canvas.alpha_composite(g)
        canvas.alpha_composite(planet, tuple(map(int,center)))
        draw=ImageDraw.Draw(canvas,'RGBA')
        for z in range(2):
            ringr=int(r+(28+z*27)*u+5*math.sin(t+z))
            draw.arc((cx-ringr,int(h*.46)-ringr,cx+ringr,int(h*.46)+ringr),0,330,fill=(54,203,246,55),width=max(1,int(2*u)))
        if kind=='earth':
            draw.ellipse((cx+180*u,cy-210*u,cx+215*u,cy-175*u),fill=(255,189,71,230))
            for j in range(6):
                x=cx+(j-2.5)*120*u+math.sin(t*1.5+j)*20*u
                y=cy+185*u+math.sin(t*3+j)*18*u
                draw.line((x-45*u,y,x+40*u,y-9*u),fill=(76,213,246,140),width=int(4*u))
        if kind in ('freeze','wind','restart'):
            for k in range(20):
                x=((k*101 + t*220*u)%(w+170*u))-150*u
                y=h*.32+((k*73)%(int(h*.34)))
                draw.line((x,y,x+95*u,y-2*u),fill=(255,99,91,140),width=max(1,int(3*u)))
        if kind=='water':
            for j in range(4):
                pts=[]
                for k in range(35):
                    x=k*w/34; yy=h*(.67+.044*j)+math.sin(k*.54+t*3+j)*11*u
                    pts.append((int(x),int(yy)))
                draw.line(pts,fill=(70,221,243,170-j*30),width=max(1,int(5*u)))
        if kind=='gravity':
            for k in range(5):
                cx2=cx+math.sin(k*2.0+t*.4)*240*u
                cy2=cy-245*u+(t*150 + k*90)%(580*u)
                draw.ellipse((cx2-10*u,cy2-10*u,cx2+10*u,cy2+10*u),fill=(255,177,67,230))
                draw.line((cx2,cy2+13*u,cx2,cy2+70*u),fill=(255,177,67,170),width=max(2,int(4*u)))
        if kind=='latitude':
            for k in range(-2,3):
                ry=cy+k*79*u
                rr=(r**2-(k*79*u)**2)**.5 if abs(k*79*u)<r else 0
                draw.arc((cx-rr,ry-22*u,cx+rr,ry+22*u),0,360,fill=(255,174,67,190 if k==0 else 100),width=max(2,int(4*u)))
            rounded_text(draw,cx,cy+385*u,'FASTER AT THE EQUATOR',int(23*u),C['orange'])
        if kind=='restart':
            for k in range(5):
                ring=r+(t*165+k*60)*u
                if ring<w*.8:
                    draw.arc((cx-ring,cy-ring,cx+ring,cy+ring),0,360,fill=(255,177,65,160-k*18),width=max(1,int(3*u)))
        if kind=='next':
            for k in range(6):
                ang=t*1.7+k*math.pi/3
                x=cx+(r+110*u)*math.cos(ang);y=cy+(r+110*u)*math.sin(ang)
                draw.ellipse((x-8*u,y-8*u,x+8*u,y+8*u),fill=(255,174,67,240))
            rounded_rect(draw,(cx-95*u,cy+300*u,cx+95*u,cy+375*u),fill=(255,174,67,230),rad=int(26*u))
            rounded_text(draw,cx,cy+337*u,'2x SPEED',int(28*u),C['dark'])
    elif kind=='structures':
        # Original kinetic-city illustration: sway, shake, moving debris and structural forces.
        skyline=[(36,340),(142,480),(244,280),(330,530),(450,370),(550,520),(632,320)]
        for i,(bx,ht) in enumerate(skyline):
            xx=(bx+math.sin(t*7+i)*9)*u;hgt=ht*u
            x1=xx-42*u;x2=xx+42*u; y2=h*.71; y1=y2-hgt
            rounded_rect(draw,(x1,y1,x2,y2),fill=(18+10*(i%2),65,115,245),rad=int(3*u),outline=(69,196,241,140))
            for col in range(2):
                for row in range(4):
                    yy=y1+(row+1)*(hgt/5)
                    rounded_rect(draw,(x1+12*u+col*24*u,yy,x1+23*u+col*24*u,yy+14*u),fill=(255,175,70,180),rad=int(2*u))
        for k in range(8):
            x=(k*110+t*195*u)%(w+30*u)
            y=h*.35+(k*73*u)%(h*.34)
            draw.line((x,y,x-43*u,y+27*u),fill=(255,82,112,155),width=max(2,int(4*u)))
        draw.line((0,h*.73,w,h*.73),fill=C['cyan'],width=max(3,int(8*u)))
    elif kind=='speed':
        r=int(w*.32);ccy=int(h*.48)
        draw.arc((cx-r,ccy-r,cx+r,ccy+r),145,395,fill=(33,91,143,255),width=max(2,int(22*u)))
        angle=145+ min(t/max(sec,0.1),1)*247
        draw.arc((cx-r,ccy-r,cx+r,ccy+r),145,angle,fill=(255,169,62,255),width=max(2,int(22*u)))
        for k in range(14):
            th=math.radians(144+k*18)
            x1=cx+(r-23*u)*math.cos(th); y1=ccy+(r-23*u)*math.sin(th)
            x2=cx+(r+9*u)*math.cos(th); y2=ccy+(r+9*u)*math.sin(th)
            draw.line((x1,y1,x2,y2),fill=(143,208,236,140),width=max(2,int(3*u)))
        rounded_text(draw,cx,ccy-6*u,'1,670',int(108*u),C['white'])
        rounded_text(draw,cx,ccy+75*u,'KM / H',int(34*u),C['cyan'])
        rounded_text(draw,cx,ccy+225*u,'AT THE EQUATOR',int(25*u),C['muted'])
    elif kind=='inertia':
        ccy=int(h*.48)
        for k in range(7):
            x=((k*121 + t*270*u)%(w+180*u))-130*u
            y=ccy+(-2+k)*47*u
            draw.line((x,y,x+110*u,y),fill=(71,228,247,180),width=max(1,int(5*u)))
            draw.polygon([(x+120*u,y),(x+95*u,y-15*u),(x+95*u,y+15*u)],fill=(71,228,247,175))
        rounded_rect(draw,(w*.19,ccy-132*u,w*.81,ccy+132*u),fill=(14,24,59,217),rad=int(32*u),outline=(89,169,241,190),width=max(2,int(3*u)))
        rounded_text(draw,cx,ccy-34*u,'MOMENTUM',int(47*u),C['white'])
        rounded_text(draw,cx,ccy+48*u,'DOES NOT VANISH',int(28*u),C['orange'])


def subtitle_chunks(text):
    words=text.replace('\n',' ').split(); out=[]
    for i in range(0,len(words),5):out.append(words[i:i+5])
    weights=[sum(len(x.strip(',.!?:;'))**.6 for x in chunk) for chunk in out]
    return out,weights

def frame(scene,idx,nseg,scene_t,scene_sec,global_t,total,w,h):
    # It is a single fully procedural visual pipeline; no third-party footage.
    base=background(w,h).copy();d=ImageDraw.Draw(base,'RGBA');u=w/720
    kind=scene['visual'];kicker=scene.get('kicker','SCIENCE / WHAT IF')
    # local parallax/shock zoom via strokes and motion, no reused templates of images
    main_scene(d,base,w,h,scene_t,kind,idx,nseg,scene_sec)
    d=ImageDraw.Draw(base,'RGBA')
    rounded_rect(d,(36*u,45*u,215*u,97*u),fill=(11,39,72,220),rad=int(22*u),outline=(65,215,235,135))
    rounded_text(d,125*u,70*u,'ODDVERSE',int(23*u),C['white'])
    rounded_text(d,w-36*u,70*u,'WHAT IF?',int(22*u),C['cyan'],anchor='rm')
    # scene titles top 18%-30%, intentionally no broad blocks across tiny captions
    rounded_text(d,w*.5,h*.155,kicker.upper(),int(23*u),C['orange'])
    title=scene['headline'].upper().split('\n')
    for q,line in enumerate(title[:3]):
        size=fit_text(d,line,w*.86,int(71*u))
        bump=1+.035*math.sin(scene_t*3.5)
        rounded_text(d,w*.5,h*.19+q*77*u,line,int(size*bump),C['white'],stroke=max(0,int(1*u)))
    # subtitle synced per scene: interpolated text weights and onset delay
    words,weights=subtitle_chunks(scene['narration'])
    elapsed=min(1,scene_t/max(.05,scene_sec-.12)); ww=sum(weights); cum=0;selected=0
    for j,value in enumerate(weights):
        cum+=value/ww
        if elapsed<=cum or j==len(words)-1:
            selected=j;break
    active=words[selected]
    boxY=int(h*.825)
    rounded_rect(d,(35*u,boxY-67*u,w-35*u,boxY+75*u),fill=(4,10,22,235),rad=int(20*u),outline=(48,86,123,115))
    content=' '.join(active).upper()
    fz=fit_text(d,content,w*.86,int(40*u))
    rounded_text(d,w/2,boxY+3*u,content,fz,C['white'])
    # Kinetic indicator moves each frame, even when the caption itself is unchanged.
    d.rounded_rectangle((int(w*.10),int(boxY+55*u),int(w*(.10+.8*max(0,min(1,scene_t/scene_sec)))),int(boxY+59*u)),radius=1,fill=C['orange'])
    # indicator and micro-source/context notice
    rounded_text(d,w*.5,h*.927,f'SCIENCE THOUGHT EXPERIMENT  •  {idx+1}/{nseg}',int(19*u),C['muted'])
    d.rounded_rectangle((0,h-12*u,w,h),radius=0,fill=(31,63,98,160))
    d.rectangle((0,h-12*u,w*min(1,max(0,global_t/total)),h),fill=C['cyan'])
    # Short wipe/fade on scene entry and exit; no static freeze-frame hold.
    fade=min(1.0,scene_t/.20,(scene_sec-scene_t)/.17)
    if fade<1:
        mask=Image.new('RGBA',(w,h),(3,8,21,int(255*(1-max(0,fade)))))
        base.alpha_composite(mask)
    return base.convert('RGB')


def video(ep,durations,tmp,preview=False):
    # Draw frames at a reasonable canvas size; upscale final master with Lanczos.
    w,h,fps=(360,640,24) if preview else (720,1280,30)
    total=sum(durations)
    vf=[] if preview else ['-vf','scale=1080:1920:flags=lanczos']
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}', '-framerate',str(fps),'-i','-', *vf, '-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    last_count=0
    try:
        for i,(sc,secs) in enumerate(zip(ep['scenes'],durations)):
            end_count=round(sum(durations[:i+1])*fps)
            count=max(1,end_count-last_count)
            print(f'  VIDEO CENA {i+1}/{len(ep["scenes"])} : {secs:.1f} s',flush=True)
            for j in range(count):
                t=j/fps
                img=frame(sc,i,len(ep['scenes']),t,count/fps,last_count/fps+t,total,w,h)
                p.stdin.write(img.tobytes())
            last_count=end_count
        p.stdin.close();p.stdin=None
        err=p.stderr.read().decode('utf8',errors='replace')
        code=p.wait()
        if code:raise RuntimeError('Erro FFmpeg video: '+err[-1500:])
    finally:
        if p.stdin:
            try:p.stdin.close()
            except BrokenPipeError:pass
        if p.poll() is None:
            p.kill();p.wait()
    return last_count/fps


def validate_output(file,min_duration=62):
    # A stream header is not enough: check sample rate, channels, and signal levels.
    probe=command(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,sample_rate,channels,width,height,avg_frame_rate:format=duration', '-of','json',str(file)])
    data=json.loads(probe.stdout)
    duration=float(data.get('format',{}).get('duration',0))
    audio=[x for x in data['streams'] if x.get('codec_type')=='audio']
    video=[x for x in data['streams'] if x.get('codec_type')=='video']
    if duration < min_duration or duration > 180:
        raise RuntimeError(f'DURACAO INVALIDA: {duration:.1f} s. Nao publicar.')
    if not video or not audio:raise RuntimeError('MP4 sem video ou sem trilha de audio!')
    if audio[0].get('codec_name')!='aac' or audio[0].get('sample_rate')!='48000' or audio[0].get('channels')!=2:
        raise RuntimeError(f'Audio fora do padrao (precisa AAC, 48kHz, stereo): {audio[0]}')
    stats=command(['ffmpeg','-hide_banner','-i',str(file),'-map','0:a:0','-af','volumedetect','-f','null','-'])
    if 'mean_volume' not in stats.stderr:
        raise RuntimeError('Nao foi possivel verificar o volume de audio do MP4.')
    match=re.search(r'mean_volume:\s*(-?[0-9.]+) dB',stats.stderr)
    if not match or float(match.group(1))<-32:
        raise RuntimeError(f'Audio demasiado baixo ou mudo. {match.group(1) if match else "desconhecido"} dB')
    print(f'OK! {duration:.1f}s; video {video[0].get("width")}x{video[0].get("height")}; audio AAC 48kHz stereo; volume {match.group(1)}dB.',flush=True)
    return duration


def render(episode,out,preview=False,teste=False,voice=None,apenas_voz=False):
    ep=json.loads(episode.read_text('utf8'))
    scenes=ep['scenes']
    if not scenes:raise RuntimeError('Nenhuma cena')
    if shutil.which('ffmpeg') is None:raise RuntimeError('FFmpeg nao encontrado (adicione ao PATH).')
    if shutil.which('ffprobe') is None:raise RuntimeError('FFprobe nao encontrado (instalacao FFmpeg incompleta).')
    if apenas_voz:scenes=scenes[:2]
    print('GERANDO NARRACAO NEURAL...' if not teste else 'GERANDO VOZ ROBOTICA DE TESTE, NAO PUBLICAR...',flush=True)
    aud,sr,durations=narrate(scenes,voice or ep.get('voice','af_heart'),teste=teste)
    length=len(aud)/sr
    out.parent.mkdir(exist_ok=True,parents=True)
    if not apenas_voz and length < ep.get('min_duration',62):
        raise RuntimeError(f'VOZ muito curta: {length:.1f}s. Aumente as falas; nao vamos publicar um video inferior a 1 minuto.')
    if length > 178:raise RuntimeError(f'Audio com {length:.1f}s excede 3 minutos.')
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        voicefile=folder/'voz.wav';music=folder/'musica.wav';visual=folder/'visual.mp4'
        # Save a separate speech-only file for checking speaker/sound problems.
        sf.write(str(voicefile),aud,sr)
        if apenas_voz:
            command(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(voicefile),'-ar','48000','-ac','2','-c:a','pcm_s16le',str(out)])
            print('AUDIO DE TESTE SALVO:',out,flush=True)
            return
        speechcopy=out.parent / ('NARRACAO_KOKORO.wav' if not teste else 'NARRACAO_ESPEAK_PREVIEW.wav')
        command(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(voicefile),'-ar','48000','-ac','2','-c:a','pcm_s16le',str(speechcopy)])
        sf.write(str(music),make_music(length,sr),sr)
        print('RENDERIZANDO CENAS EM MOVIMENTO...',flush=True)
        visual_length=video(ep,durations,visual,preview=preview)
        print('MIXANDO NARRACAO EM ALTO VOLUME E TRILHA BAIXA...',flush=True)
        cmd=['ffmpeg','-y','-hide_banner','-loglevel','error',
             '-i',str(visual),'-i',str(voicefile),'-i',str(music),
             '-filter_complex',
             '[1:a]highpass=f=85,acompressor=threshold=0.13:ratio=2.2:attack=8:release=100,volume=2.4,loudnorm=I=-16:TP=-1.5:LRA=8,aresample=48000,pan=stereo|c0=c0|c1=c0[v];'
             '[2:a]volume=0.13,aresample=48000,pan=stereo|c0=c0|c1=c0[m];'
             '[v][m]amix=inputs=2:duration=first:normalize=0,aresample=48000[a]',
             '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k',
             '-ar','48000','-ac','2','-t',str(visual_length),'-movflags','+faststart',str(out)]
        command(cmd)
    print('VALIDANDO VIDEO E SOM...',flush=True)
    validate_output(out, min_duration=ep.get('min_duration',62))
    if teste: print('VOZ ROBO DE TESTE. NAO PUBLICAR. RODE 03_GERAR_SHORT_80S_WINDOWS.BAT PARA KOKORO.',flush=True)
    print('PRONTO:',out,flush=True)


def main():
    ap=argparse.ArgumentParser(description='ODDVERSE V3. Sem acesso a contas nem upload automatico.')
    ap.add_argument('--episodio',type=Path,default=ROOT/'episodios'/'01_TERRA_PAROU_80S.json')
    ap.add_argument('--saida',type=Path,default=ROOT/'saida'/'EP01_TERRA_PAROU_80S.mp4')
    ap.add_argument('--voz',default=None,help='af_heart, af_sarah ou am_michael')
    ap.add_argument('--preview',action='store_true',help='Renderiza preview 360x640 24fps')
    ap.add_argument('--teste',action='store_true',help='AUDIO ROBOTICO espeak PARA TESTAR; nao publicar')
    ap.add_argument('--apenas-voz',action='store_true',help='Gera primeiros dois trechos em WAV para conferir o TTS')
    opt=ap.parse_args()
    render(opt.episodio,opt.saida,preview=opt.preview,teste=opt.teste,voice=opt.voz,apenas_voz=opt.apenas_voz)
if __name__=='__main__':main()


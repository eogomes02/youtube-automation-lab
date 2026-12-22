"""Under The Click – synthetic media video renderer.

This creates motion graphics entirely from AI-authored scripts, computer-generated artwork
and synthetic AI voice. For the final video, use Kokoro. `espeak` is ONLY an offline
voice placeholder for checking the rendering pipeline.

Requires Python 3.10–3.13, ffmpeg on PATH. No YouTube credentials are used.
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile, wave, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import soundfile as sf

BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
CYAN=(0,212,233); AMBER=(255,174,52); WHITE=(236,246,249); GRAY=(126,164,180)
FONT_PATHS=[
 '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',
 'C:/Windows/Fonts/arialbd.ttf',
 'C:/Windows/Fonts/segoeuib.ttf',
 '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
]
FONT_TEXT=[
 '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
 'C:/Windows/Fonts/segoeui.ttf',
 'C:/Windows/Fonts/arial.ttf',
 '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
]

def font(size,bold=True):
    for f in (FONT_PATHS if bold else FONT_TEXT):
        if Path(f).exists(): return ImageFont.truetype(f,round(size))
    return ImageFont.load_default()

def exec_ok(cmd):
    p=subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode: raise RuntimeError('Command failed: '+' '.join(map(str,cmd))+'\n'+p.stderr[-1000:])
    return p

def produce_audio(parts, out, backend, tmp):
    arrays=[]; sr=24000; durations=[]
    if backend=='kokoro':
        try:
            from kokoro import KPipeline
        except ImportError as e:
            raise RuntimeError('Install requirements first; this needs neural Kokoro TTS. '+str(e))
        # Keep inference on CPU; avoids reliance on AMD CUDA/ROCm Windows.
        try: pipeline=KPipeline(lang_code='a',device='cpu')
        except TypeError: pipeline=KPipeline(lang_code='a')
    elif backend=='espeak':
        if not shutil.which('espeak'): raise RuntimeError('espeak is not installed. For production use Kokoro TTS.')
    else: raise ValueError(backend)
    for i,segment in enumerate(parts):
        script=segment['voice']
        if backend=='kokoro':
            chunks=[]
            for _, _, audio in pipeline(script, voice=segment.get('voice_id','am_michael'), speed=1.0, split_pattern=r'\n+'):
                chunks.append(np.asarray(audio,dtype=np.float32).flatten())
            if not chunks: raise RuntimeError('TTS returned no audio for segment '+str(i))
            clip=np.concatenate(chunks)
        else:
            f=tmp/f'espeak_{i:02d}.wav'
            exec_ok(['espeak','-v','en-us','-s','155','-p','38','-w',str(f),script])
            raw,orig=sf.read(f, dtype='float32')
            if raw.ndim>1: raw=raw.mean(axis=1)
            if orig!=sr:
                from scipy.signal import resample_poly
                from math import gcd
                k=gcd(sr,orig)
                raw=resample_poly(raw,sr//k,orig//k)
            clip=raw
        arrays.append(clip)
        gap=np.zeros(int(sr*0.28),dtype=np.float32)
        arrays.append(gap)
        durations.append((len(clip)+len(gap))/sr)
        print(f'  [voice] {i+1}/{len(parts)}: {durations[-1]:.1f}s',flush=True)
    narration=np.concatenate(arrays)
    sf.write(str(out),narration,sr,subtype='PCM_16')
    return durations

def gen_bg(w,h):
    # original procedural background: no stock images or reused movie footage
    y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]
    top=np.array([5,13,25],dtype=np.float32)[None,None,:]
    bottom=np.array([8,31,43],dtype=np.float32)[None,None,:]
    a=np.broadcast_to(top*(1-y)+bottom*y,(h,w,3))
    bg=Image.fromarray(a.astype(np.uint8),'RGB')
    d=ImageDraw.Draw(bg)
    step=max(36,int(w/13))
    for x in range(0,w,step): d.line((x,0,x,h),fill=(11,51,67),width=1)
    for yy in range(0,h,step): d.line((0,yy,w,yy),fill=(10,45,56),width=1)
    for i in range(45):
        xx=(i*137)%w; yy=(i*251)%h
        d.ellipse((xx,yy,xx+2,yy+2),fill=(21,90,110))
    return bg

def multiline(draw, text, f, maxwidth):
    words=text.split()
    lines=[]; cur=''
    for word in words:
        q=(cur+' '+word).strip()
        if cur and draw.textbbox((0,0),q,font=f)[2]>maxwidth:
            lines.append(cur);cur=word
        else: cur=q
    if cur: lines.append(cur)
    return lines

def rounded(d,rect,r,fill,outline=None,width=1):
    d.rounded_rectangle(tuple(map(int,rect)),radius=max(2,int(r)),fill=fill,outline=outline,width=max(1,int(width)))

def draw_theme(d,theme,w,h,t,short,scale):
    cx=w//2; cy=int(h*(.53 if short else .57)); area=min(w,h)
    rw=int(area*(.36 if short else .25)); rh=int(area*(.33 if short else .27))
    # background rings create subtle animation
    r=int(area*(.30+.02*math.sin(t*3)))
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(15,102,115),width=max(2,int(3*scale)))
    d.ellipse((cx-r-25,cy-r-25,cx+r+25,cy+r+25),outline=(15,61,83),width=max(2,int(2*scale)))
    if theme=='trial':
        rounded(d,(cx-rw,cy-int(.46*rh),cx+rw,cy+int(.46*rh)),30*scale,(13,42,54),outline=CYAN,width=max(1,int(4*scale)))
        d.text((cx,cy-38*scale),'START FREE',anchor='mm',font=font(40*scale),fill=WHITE)
        rounded(d,(cx-int(rw*.72),cy+20*scale,cx+int(rw*.72),cy+92*scale),16*scale,CYAN)
        d.text((cx,cy+57*scale),'TRIAL',anchor='mm',font=font(37*scale),fill=(5,17,29))
    elif theme=='timer':
        r=int(132*scale)
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(12,43,57),outline=CYAN,width=max(1,int(7*scale)))
        angle=math.pi*2*((t*.15)%1)
        d.line((cx,cy,cx+r*.74*math.sin(angle),cy-r*.74*math.cos(angle)),fill=AMBER,width=max(1,int(8*scale)))
        d.ellipse((cx-8*scale,cy-8*scale,cx+8*scale,cy+8*scale),fill=WHITE)
        d.text((cx,cy+175*scale),'AUTO RENEWAL',anchor='mm',font=font(26*scale),fill=AMBER)
    elif theme in ('charge','receipt'):
        rounded(d,(cx-220*scale,cy-155*scale,cx+220*scale,cy+145*scale),24*scale,(14,42,56),outline=CYAN,width=max(1,int(3*scale)))
        d.text((cx-180*scale,cy-108*scale),'BILLING',font=font(28*scale),fill=GRAY)
        d.text((cx,cy-20*scale),'$29.99',anchor='mm',font=font(75*scale),fill=AMBER)
        d.line((cx-174*scale,cy+40*scale,cx+174*scale,cy+40*scale),fill=(48,107,128),width=max(1,int(2*scale)))
        d.text((cx,cy+88*scale),'RENEWAL',anchor='mm',font=font(27*scale),fill=WHITE)
    elif theme=='cancel':
        rounded(d,(cx-205*scale,cy-157*scale,cx+205*scale,cy+148*scale),24*scale,(15,41,55),outline=CYAN,width=max(1,int(3*scale)))
        for k,word in enumerate(['ACCOUNT','BILLING','SUBSCRIPTION']):
            y0=cy-110*scale+k*74*scale
            rounded(d,(cx-174*scale,y0,cx+174*scale,y0+57*scale),10*scale,(21,63,76))
            d.text((cx,y0+28*scale),word,anchor='mm',font=font(25*scale),fill=WHITE)
        rounded(d,(cx-174*scale,cy+112*scale,cx+174*scale,cy+165*scale),9*scale,AMBER)
        d.text((cx,cy+138*scale),'CANCEL PLAN',anchor='mm',font=font(24*scale),fill=(5,17,29))
    elif theme=='checklist':
        for j,word in enumerate(['PRICE AFTER TRIAL','RENEWAL DATE','CANCEL INSTRUCTIONS']):
            yy=cy-128*scale+j*110*scale
            rounded(d,(cx-221*scale,yy,cx+221*scale,yy+82*scale),16*scale,(15,45,60),outline=(25,104,120))
            d.ellipse((cx-195*scale,yy+20*scale,cx-150*scale,yy+64*scale),fill=CYAN)
            d.line((cx-184*scale,yy+43*scale,cx-171*scale,yy+54*scale,cx-160*scale,yy+30*scale),fill=(5,17,29),width=max(1,int(4*scale)))
            d.text((cx-132*scale,yy+42*scale),word,anchor='lm',font=font(22*scale),fill=WHITE)
    else:
        d.ellipse((cx-142*scale,cy-142*scale,cx+142*scale,cy+142*scale),outline=CYAN,width=max(1,int(12*scale)))
        d.line((cx-10*scale,cy-47*scale,cx+55*scale,cy+13*scale,cx+4*scale,cy+26*scale,cx+19*scale,cy+79*scale,cx-27*scale,cy+43*scale,cx-74*scale,cy+73*scale,cx-10*scale,cy-47*scale),fill=AMBER,width=max(1,int(11*scale)),joint='curve')
        d.text((cx,cy+196*scale),'UNDER THE CLICK',anchor='mm',font=font(31*scale),fill=WHITE)

def render_frames(parts,durations,video_path,format_type,preview):
    short=format_type=='short'; w,h=(432,768) if preview and short else ((720,1280) if short else ((960,540) if preview else (1280,720)))
    fps=12 if preview else 18
    bg=gen_bg(w,h)
    scale=w/(720 if short else 1280)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate',str(fps),'-i','-','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(video_path)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        for j,(seg,duration) in enumerate(zip(parts,durations)):
            frames=max(1,round(duration*fps))
            for n in range(frames):
                t=n/fps; advance=n/max(1,frames-1)
                img=bg.copy();d=ImageDraw.Draw(img)
                # branding and side markers
                d.rectangle((0,0,w,int(9*scale)),fill=CYAN)
                d.text((int(48*scale),int(53*scale)), 'UNDER THE CLICK',font=font(25*scale),fill=GRAY)
                d.text((int(w-35*scale),int(57*scale)),f'{j+1:02d}/{len(parts):02d}',anchor='ra',font=font(20*scale),fill=GRAY)
                # kinetic editorial composition
                cy=int(h*(.29 if short else .25)); center=w//2
                d.text((center,cy-int(96*scale)),seg['kicker'][:33],anchor='mm',font=font(22*scale),fill=AMBER)
                headline=seg['headline']
                f=font((61 if short else 64)*scale)
                lines=multiline(d,headline,f,w-int(70*scale))
                for li,line in enumerate(lines):
                    d.text((center,cy+li*68*scale),line,anchor='mm',font=f,fill=WHITE,stroke_width=0)
                draw_theme(d,seg.get('theme','outro'),w,h,t,short,scale)
                # subtitle: pair text into short phrases and approximate duration allocation
                spoken=seg['voice']; words=spoken.split()
                maxwords=7 if short else 12
                phrases=[' '.join(words[k:k+maxwords]) for k in range(0,len(words),maxwords)] or ['']
                phraseindex=min(len(phrases)-1,int(advance*len(phrases)))
                subtitle=phrases[phraseindex]
                ty=int(h*(.80 if short else .89))
                sy=int((42 if short else 30)*scale)
                fs=font((31 if short else 29)*scale)
                for z,line in enumerate(multiline(d,subtitle,fs,w-int(95*scale))):
                    bbox=d.textbbox((0,0),line,font=fs);width=bbox[2]-bbox[0]
                    x=center-width//2
                    rounded(d,(x-11*scale,ty+z*sy-3*scale,x+width+11*scale,ty+z*sy+sy),6*scale,(7,18,29))
                    d.text((center,ty+z*sy),line,anchor='mt',font=fs,fill=WHITE)
                # thin motion bar across bottom
                prog=(sum(durations[:j])+t)/sum(durations)
                d.rectangle((0,h-int(14*scale),int(w*prog),h),fill=CYAN)
                try: p.stdin.write(img.tobytes())
                except BrokenPipeError: raise RuntimeError(p.stderr.read().decode(errors='replace')[-1000:])
            print(f'  [animation] scene {j+1}/{len(parts)}',flush=True)
    finally:
        if p.stdin: p.stdin.close()
    error=p.stderr.read().decode(errors='replace')
    rc=p.wait()
    if rc: raise RuntimeError('ffmpeg animation failed: '+error[-1200:])
    return fps,w,h

def create_ambient(out,duration):
    # Synthetic ambient bed, original tones; no recordings, sampled tracks or Content ID samples.
    sr=24000; n=int(duration*sr); times=np.arange(n,dtype=np.float32)/sr
    slow=np.sin(2*np.pi*0.075*times)
    signal=(.006*np.sin(2*np.pi*55*times)+.003*np.sin(2*np.pi*82.5*times))*(.55+.45*slow)
    fade=np.minimum(1,np.minimum(times/1.0,(duration-times)/1.0))
    sf.write(str(out),(signal*np.maximum(fade,0)).astype(np.float32),sr,subtype='PCM_16')

def main():
    pa=argparse.ArgumentParser()
    pa.add_argument('--episode',required=True,type=Path)
    pa.add_argument('--tts',choices=['kokoro','espeak'],default='kokoro')
    pa.add_argument('--preview',action='store_true',help='Fast 432x768 preview with lower framerate')
    pa.add_argument('--output',type=Path)
    opt=pa.parse_args()
    if not shutil.which('ffmpeg'): raise SystemExit('ERROR: ffmpeg not on PATH. Install FFmpeg, then retry.')
    obj=json.loads(opt.episode.read_text(encoding='utf8'))
    parts=obj['segments'];fmt=obj.get('format','short')
    out=opt.output or (ROOT/'06_Previews'/(opt.episode.stem+'_FINAL.mp4'))
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as s:
        td=Path(s);wav=td/'narration.wav';vid=td/'video.mp4';ambient=td/'ambient.wav'
        print('Generating synthetic narration...',flush=True)
        durations=produce_audio(parts,wav,opt.tts,td)
        print('Rendering original motion graphics...',flush=True)
        render_frames(parts,durations,vid,fmt,opt.preview)
        create_ambient(ambient,sum(durations))
        print('Mixing soundtrack...',flush=True)
        exec_ok(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(vid),'-i',str(wav),'-i',str(ambient),'-filter_complex','[1:a]volume=1.0[n];[2:a]volume=0.35[b];[n][b]amix=inputs=2:duration=first:dropout_transition=0[a]','-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',str(out)])
    print('DONE:',out.resolve())
    if opt.tts=='espeak': print('DEMO ONLY: espeak is a robotic placeholder. Re-render with --tts kokoro before publication.')

if __name__=='__main__':main()


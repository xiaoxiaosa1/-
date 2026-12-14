import numpy as np, wave, re, subprocess as sp, hashlib, json
from pathlib import Path
from aishell_vc import STEMS
R=24000
def n(t):return round(t*R)
def load(f):
    with wave.open(str(f)) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(R,1,2)
        return np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
def save(f,x):
    assert np.max(abs(x))<.99 and np.isfinite(x).all()
    with wave.open(f,'wb') as w:
        w.setparams((1,2,R,0,'NONE',''))
        w.writeframes(np.rint(x*32768).astype('<i2').tobytes())
def meter(x):
    p=sp.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar','24000','-ac','1','-i','-','-af','ebur128=peak=true','-f','null','-'],input=x.astype('<f4').tobytes(),stderr=sp.PIPE,check=True)
    msg=p.stderr.decode(errors='replace').split('Summary:')[-1]
    return [float(re.search(k+r':\s+([-\d.]+)',msg)[1]) for k in ('I','Peak')]
lines = dict(zip(STEMS, ['顾客只需点击机器人脸部的显示屏','选好自己喜欢的饮料品种','餐厅的制作台就会实时收到订单消息']))
meta=json.loads(Path('report.json').read_text())
allparts=[]
html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>仙狐 · 普通话转换对照</title><style>body{max-width:840px;margin:5vh auto;padding:0 5%;background:#faf6ee;color:#362726;font:16px/1.7 system-ui}article{padding:20px;background:white;border-radius:14px;margin:16px 0}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:18px}audio{width:100%}small{color:#974226}</style><small>仙狐 / 03 · AISHELL-1</small><h1>真人普通话经过 q02，发音变了吗？</h1><p>左侧或上方是真人原录，另一条是音色转换。响度统一为 −23 LUFS。留意「喜欢」「制作」「实时」的声母、声调和咬字。</p>"""
for stem in STEMS:
    assert hashlib.sha256(Path(stem+'.wav').read_bytes()).hexdigest()==meta[stem]['input_sha256']
    html+=f'<article><small>{stem}</small><h2>{lines[stem]}</h2><section>'
    pair=[]
    for suf,title in [('', '真人普通话'),('_vc','q02 转换')]:
        f=stem+suf
        x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f+'.wav','-ar','24000','-ac','1','-f','f32le','-']),'<f4')
        l,p=meter(x)
        x=x*10**((-23-l)/20)
        dest=f+'_match.wav'
        save(dest,x)
        ll,pp=meter(load(dest))
        assert abs(ll+23)<.21 and pp<-1
        print(f,len(x)/R,ll,pp)
        html+=f'<div>{title}<audio controls src="{dest}"></audio></div>'
        pair.extend([x,np.zeros(n(.38))])
    save(stem+'_ab.wav',np.concatenate(pair))
    allparts.extend(pair+[np.zeros(n(.55))])
    html+='</section></article>'
save('compare.wav',np.concatenate(allparts))
Path('index.html').write_text(html+"""<p>来源为 <a href="https://www.openslr.org/33/">AISHELL-1</a>，说话人 S0002。未使用中文 TTS。<script>document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>{if(a!==e.target)a.pause()}),true)</script></html>""",'utf8')

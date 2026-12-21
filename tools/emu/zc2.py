import sys, wave, struct
def load(wp, op):
    w=wave.open(wp); r=w.getframerate(); ch=w.getnchannels(); raw=w.readframes(w.getnframes())
    s=struct.unpack('<%dh'%(len(raw)//2), raw); m=s[::ch]
    return m, r, [float(x) for x in open(op)]
step=60/127/4; bar=16*step
for wp, op in zip(sys.argv[1::2], sys.argv[2::2]):
    m, r, t = load(wp, op)
    t0=t[0]; groups={}
    for x in t:
        ph=((x-t0)%bar)/step
        k='step1' if min(ph, 16-ph)<0.5 else ('step2' if abs(ph-1.32)<0.5 else 'other %.2f'%ph)
        a=int((x+0.005)*r); seg=m[a:a+int(0.04*r)]
        z=sum(1 for i in range(1,len(seg)) if (seg[i-1]<0)!=(seg[i]<0))
        pk=max(abs(v) for v in seg)
        groups.setdefault(k,[]).append((z,pk))
    print(op, {k:(len(v), round(sum(z for z,_ in v)/len(v),1), round(sum(p for _,p in v)/len(v))) for k,v in groups.items()})

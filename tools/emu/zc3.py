import sys, wave, struct
w=wave.open(sys.argv[1]); r=w.getframerate(); ch=w.getnchannels(); raw=w.readframes(w.getnframes())
m=struct.unpack('<%dh'%(len(raw)//2), raw)[::ch]; t=[float(x) for x in open(sys.argv[2])]
step=60/127/4; bar=16*step; t0=t[0]; rows={}
for x in t:
    ph=((x-t0)%bar)/step; b=int((x-t0+step/2)//bar)+1
    k='s1' if min(ph,16-ph)<0.5 else ('s2' if abs(ph-1.32)<0.5 else '?')
    a=int((x+0.005)*r); seg=m[a:a+int(0.04*r)]
    rows.setdefault(b,{})[k]=sum(1 for i in range(1,len(seg)) if (seg[i-1]<0)!=(seg[i]<0))
print(' '.join('bar%d:%s'%(b,'/'.join(str(rows[b].get(k,'-')) for k in ('s1','s2'))) for b in sorted(rows)))

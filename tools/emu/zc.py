import sys, wave, struct
w=wave.open(sys.argv[1]); r=w.getframerate(); ch=w.getnchannels(); raw=w.readframes(w.getnframes())
s=struct.unpack('<%dh'%(len(raw)//2), raw); m=s[::ch]
t=[float(x) for x in open(sys.argv[2])]
out=[]
for x in t[:8]:
    a=int((x+0.005)*r); seg=m[a:a+int(0.04*r)]
    out.append(sum(1 for i in range(1,len(seg)) if (seg[i-1]<0)!=(seg[i]<0)))
print('zero crossings in 5-45 ms after each of the first hits:', out)

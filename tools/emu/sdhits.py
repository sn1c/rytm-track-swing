import sys; t=[float(x) for x in open(sys.argv[1])]; s=60/127/4; t0=t[0]
sd=[round(x-t0,2) for x in t if 4.5<((x-t0)%(16*s))/s<7]
print(sys.argv[1], len(t), 'SD hits at', sd)

import sys, struct; sys.path.insert(0,'tools'); import swingtest as st
fw,s=sys.argv[1],sys.argv[2]; p=st.PATTERN0
w=struct.unpack('>16H', st.peek(fw,s,p,32)); m=st.peek(fw,s,p+0x140,16)
print('trigs', ' '.join('%04x'%x for x in w)); print('micro', ' '.join('%d'%(b-256 if b>127 else b) for b in m))

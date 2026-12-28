import sys,struct;sys.path.insert(0,sys.argv[1])
from m import *
def parse(b):
    n=struct.unpack_from('<I',b,4)[0];p=8;names={}
    for _ in range(n):
        l=0;s=0
        while 1:
            c=b[p];p+=1;l|=(c&127)<<s;s+=7
            if c<128:break
        t=b[p:p+l].decode('latin1');p+=l;names[struct.unpack_from('<I',b,p)[0]]=t;p+=4
    out=[]
    while p+10<=len(b):
        i,v,sz=struct.unpack_from('<IHI',b,p);p+=10;out.append((names[i],v,b[p:p+sz]));p+=sz
    return names,out
if __name__=='__main__':
    for n in ['anorien','angmar','adorn river']:
        b=unpack(open(R+f'map mp {n}/map mp {n}.map','rb').read());names,c=parse(b)
        print('==',n,b[:4],len(b),len(names))
        for a,v,d in c:print(a,'v',v,len(d),d[:44].hex())

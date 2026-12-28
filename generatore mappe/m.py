import re,os,struct,collections,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import gioco
R=(gioco.trova() or 'C:/AgeoftheRing').replace('\\','/').rstrip('/')+'/aotr/maps/'
def unpack(b):
    if b[:4]!=b'EAR\0': return b
    d=b[8:]; i=2; n=4 if d[0]&0x80 else 3
    if d[0]&1: i+=n
    i+=n; o=bytearray()
    while i<len(d):
        c=d[i]
        if c<0x80: p=c&3;l=((c>>2)&7)+3;f=((c&0x60)<<3)+d[i+1]+1;i+=2
        elif c<0xC0: p=d[i+1]>>6;l=(c&63)+4;f=((d[i+1]&63)<<8)+d[i+2]+1;i+=3
        elif c<0xE0: p=c&3;l=((c&12)<<6)+d[i+3]+5;f=((c&16)<<12)+(d[i+1]<<8)+d[i+2]+1;i+=4
        elif c<0xFC: p=((c&31)<<2)+4;l=0;i+=1
        else: p=c&3;o+=d[i+1:i+1+p];break
        o+=d[i:i+p];i+=p
        for _ in range(l):o.append(o[-f])
    return bytes(o)
def objs(b):
    n=struct.unpack_from('<I',b,4)[0];p=8;names={}
    for _ in range(n):
        l=0;s=0
        while 1:
            c=b[p];p+=1;l|=(c&127)<<s;s+=7
            if c<128:break
        t=b[p:p+l].decode('latin1');p+=l;names[struct.unpack_from('<I',b,p)[0]]=t;p+=4
    out=[]
    while p+10<=len(b):
        i,v,sz=struct.unpack_from('<IHI',b,p);p+=10
        if names.get(i)=='ObjectsList':
            q=p
            while q<p+sz:
                j,v,z=struct.unpack_from('<IHI',b,q);q+=10
                x,y,_,a,f,l=struct.unpack_from('<ffffIH',b,q)
                out.append((b[q+22:q+22+l].decode('latin1'),x,y));q+=z
        p+=sz
    return out
if __name__=='__main__':
    t=open(R+'mapcache.ini',errors='replace').read()
    c=[]
    for m in re.finditer(r'MapCache (\S+)(.*?)\nEND',t,re.S):
        k,v=m.groups()
        if 'numPlayers = 4' in v and 'isMultiplayer = yes' in v:
            n=re.sub(r'_([0-9A-F]{2})',lambda x:chr(int(x[1],16)),k)
            e=re.search(r'extentMax = X:(\S+) Y:(\S+)',v).groups()
            s=re.findall(r'Player_\d_Start = X:(\S+) Y:(\S+)',v)
            c.append((n,e,s))
    print(len(c))
    tot=collections.Counter();pres=collections.Counter();ok=0
    for n,e,s in c:
        try:o=objs(unpack(open(R+'../'+n.replace('\\','/'),'rb').read()))
        except Exception as x:print('ERR',n,repr(x));continue
        ok+=1;k=collections.Counter(a.split('/')[-1] for a,_,_ in o);tot+=k;pres.update(k.keys())
        kk={a:b for a,b in k.items() if re.search('lair|inn|outpost|settlement|signal|expansion|castle|plot|creep|flag|harbor|treasure|farm',a,re.I)}
        if ok<=14:print(n.split('\\')[-1],e,[(int(float(a)),int(float(b))) for a,b in s],kk)
    print(ok);print([(a,b,tot[a]) for a,b in pres.most_common(400) if re.search('lair|inn|outpost|settlement|signal|castle|plot|creep|flag|treasure|start|camp|hole|mound|gollum|warg|troll|goblin|spider|barrow',a,re.I)])

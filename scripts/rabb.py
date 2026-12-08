"""«رب»: ‹پروردگار› ← ‹صاحب‌اختیار› در خبر؛ ندا (‹پروردگارا›، ‹پروردگارِ من/ما،›) می‌ماند. تصمیمِ نگهبانِ پروژه ۱۵ آذر ۱۴۰۵. --dry فقط می‌شمارد."""
import re,glob,sys,os
V=re.compile(r'پروردگار(ِ من|ِ ما|م|مان)(?=[،؛])')
KHABAR=re.compile(r'((?<!ای )الله،|به|است|از|نزدِ)\s*$')
def conv(l):
    out,i,voc=[],0,0
    for m in V.finditer(l):
        if not KHABAR.search(l[max(0,m.start()-12):m.start()]):
            out.append(l[i:m.start()]+'\0'+m.group()[len('پروردگار'):]); i=m.end(); voc+=1
    out.append(l[i:]); s=''.join(out)
    s=re.sub(r'پروردگارا(?!ن)','\1',s)
    n=s.count('پروردگار'); s=s.replace('پروردگار','صاحب‌اختیار')
    return s.replace('\0','پروردگار').replace('\1','پروردگارا'), n, voc
if __name__=='__main__':
    assert conv('بگو: سوگند به پروردگارم، بی‌گمان')[0]=='بگو: سوگند به صاحب‌اختیارم، بی‌گمان'
    assert conv('گفت: ای الله، پروردگارِ ما، مائده')[0]=='گفت: ای الله، پروردگارِ ما، مائده'
    assert conv('مگر اینکه الله، پروردگارمان، بخواهد')[0]=='مگر اینکه الله، صاحب‌اختیارمان، بخواهد'
    assert conv('«پروردگارِ من، مرا ببخش» پروردگاران پروردگارا')[0]=='«پروردگارِ من، مرا ببخش» صاحب‌اختیاران پروردگارا'
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'method', 'readings'))
    T=[0,0]
    for f in sorted(glob.glob('[0-9][0-9][0-9].md')):
        s=open(f).read(); t,n,v=conv(s); T[0]+=n; T[1]+=v
        if t!=s and '--dry' not in sys.argv: open(f,'w').write(t)
    print('خبر عوض شد:',T[0],'ندای پروردگارِ…، ماند:',T[1])

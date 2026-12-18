import json,re
logo=open('/home/claude/ionext-reels/motor/assets/logo.svg').read()
logo=re.sub(r'<\?xml.*?\?>','',logo); logo=re.sub(r'<!--.*?-->','',logo,flags=re.S)
logo=logo.replace('<svg ','<svg width="100%" height="100%" ',1).replace('fill="none"','fill="#ffffff"',1)
h=open('estudio.html').read().replace('__CAPS__',open('caps.json').read()).replace('__LOGO__',logo.replace('`',''))
open('estudio_build.html','w').write(h)

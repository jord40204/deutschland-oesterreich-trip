import re
h=open('page.html',encoding='utf8').read();d=open('data.json',encoding='utf8').read().replace('</','<\\/')
n=re.sub(r'<meta name="claude:search"[^>]*>','<meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer">',h)
assert n!=h
open('../index.html','w',encoding='utf8',newline='\n').write(n.replace('/*DATA*/null',d));print('index.html OK')

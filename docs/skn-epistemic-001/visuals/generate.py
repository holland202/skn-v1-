from math import sin,cos,pi,sqrt
from scipy.stats import t
from xml.etree import ElementTree as ET
from pathlib import Path
def label(x,y,s,size=19,color='#17324a',weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{s}</text>'
def start(title,sub):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 580" font-family="DejaVu Sans, sans-serif"><title>{title}</title><rect width="1080" height="580" fill="#f6f9fc"/>'+label(40,44,'SKN-EPISTEMIC-001   /   REVISION 1',16,'#00776e',700)+label(40,95,title,35,weight=700)+label(40,132,sub)
def save(name,s):
    s+=label(40,550,'HOLLAND   /   SKN                                      DEVELOPMENT ONLY     •     NO CONFIRMATION DATA',15,'#41617a',700)+'</svg>\n'
    ET.fromstring(s)
    Path(name+'.svg').write_text(s)
s=start('What should a replacement agent inherit?', 'Two of 16 slots change hands. Only surviving neighbors can send their observations.')
p=[(220+153*cos((i-4)*pi/8),334+153*sin((i-4)*pi/8)) for i in range(16)]
for i,(x,y) in enumerate(p):
    for j in (1,2):
        a,b=p[(i+j)%16]
        s+=f'<path d="M{x} {y} L{a} {b}" stroke="#9db3c5" stroke-width="2"/>'
for i,(x,y) in enumerate(p):
    c='#b64020' if i<2 else '#00776e'
    s+=f'<circle cx="{x}" cy="{y}" r="20" fill="{c}"/>'+label(x,y+6,i,17,'white',700,'middle')
s+=label(220,326,'Slots 0 and 1',19,'#b64020',700,'middle')+label(220,351,'are replaced',18,anchor='middle')
for i,(a,b) in enumerate([('Start fresh','Measure a random state.'),('Inherit','Keep the estimate and try a nearby state.'),('Filter by age','Inherit only if the reading is recent.'),('Check locally','Re-measure and restart on disagreement.'),('Filter and check','Apply the age filter before measuring.'),('Inherit and measure','Keep the state and replace its estimate.')]):
    y=180+i*61
    s+=label(457,y,'A'+str(i),21,'#00776e',700)+label(511,y,a,21,weight=700)+label(511,y+24,b,18)
save('handover',s)
q=t.ppf(1199/1200,99)
s=start('Two scoring errors can change the verdict','Synthetic paired differences   /   100 pairs   /   six contrasts   /   family error rate 0.01')
X=lambda b:645+(b-.010)*3600000
s+='<path d="M645 189V454" stroke="#526b81" stroke-dasharray="6 5" stroke-width="2"/>'+label(645,176,'Margin 0.010',17,anchor='middle')
for i,(name,v) in enumerate([('STAT-01   Correct',.01640-q*.002),('Old five-contrast cutoff',.01640-t.ppf(.999,99)*.002),('STAT-04   Correct',.01645-q*.002),('Population SD substituted',.01645-q*.002*sqrt(.99))]):
    assert (v>.01)==bool(i%2)
    y=222+i*66
    c='#b64020' if i%2 else '#00776e'
    s+=label(40,y+6,name,19,weight=700 if i%2==0 else 400)+f'<path d="M350 {y}H905" stroke="#cbd8e3"/><circle cx="{X(v)}" cy="{y}" r="9" fill="{c}"/>'+label(1035,y+6,f'{v:.8f}',19,c,700,'end')
s+=label(645,493,'Lower confidence bound   /   Only values above the margin support superiority.',19,anchor='middle')
save('scorer',s)

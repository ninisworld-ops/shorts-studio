import sys; sys.path.insert(0,'/home/claude/shorts-studio/studio'); sys.path.insert(0,'.')
from art import *
from chars import *
from PIL import ImageFont
sheet=gradient(2600,1700,[(0,rgb('f3ead8')),(1,rgb('e2d2b8'))])
F=ImageFont.truetype('/home/claude/shorts-studio/assets/fonts/fredoka-latin-600-normal.ttf',40)
def put(sp,x,y,label):
    img,ax,ay=sp; sheet.alpha_composite(img,(int(x-ax),int(y-ay)))
    ImageDraw.Draw(sheet).text((x,y+30),label,font=F,fill=(40,30,60),anchor='mt')
for i,(e,p,kw) in enumerate([('happy','down',{}),('joy','clap',{}),('surprised','cheeks',{}),('puzzled','mitten',{}),('shh','peek',{}),('gentle','offer',{}),('happy','reach',dict(tiptoe=1)),('joy','raise',dict(coat=True))]):
    put(maya(340,0.3,1,e,p,**kw),170+i*320,700,f'{e}/{p}')
for i,(o,kw,l) in enumerate([(0,dict(ribbon=True),'cone'),(0.4,dict(ribbon=True),'peek'),(1,dict(expr='scared',hold_mitten=True,shiver=0.5),'scared'),(1,dict(expr='sad',paws_up=True),'plead'),(1,dict(expr='joy'),'joy'),(1,dict(expr='surprised',facing=-1),'surprised')]):
    put(bramble(300,0.3,**kw,open_=o),200+i*330,1450,l)
put(mitten_bed(330,0.2),2300,1500,'mitten bed')
sheet.convert('RGB').save('charsheet.png')

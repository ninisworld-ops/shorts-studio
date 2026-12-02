import sys; sys.path.insert(0,'/home/claude/shorts-studio/studio')
from art import *
from PIL import ImageFont
sheet=gradient(2400,1500,[(0,rgb('dfe8f8')),(1,rgb('c5d3ee'))])
F=ImageFont.truetype('/home/claude/shorts-studio/assets/fonts/fredoka-latin-700-normal.ttf',44)
def put(sp,x,y,label):
    img,ax,ay=sp; sheet.alpha_composite(img,(int(x-ax),int(y-ay)))
    d=ImageDraw.Draw(sheet); d.text((x,y+40),label,font=F,fill=(40,30,60),anchor='mt')
row=[('happy',{}),('sad',dict(tear=True,droop=0.6)),('worried',dict(droop=0.3)),('determined',{}),('surprised',{}),('joy',{}),('smile_closed',{}),('tired',dict(droop=0.9,tear=True))]
for i,(e,kw) in enumerate(row):
    put(snowy(220,t=0.3,expr=e,**kw),160+i*290,560,e)
put(snowy(220,expr='determined',arm_up=1.0),160,1300,'ringing')
put(deer(330,expr='cry',tear=True),600,1300,'fawn crying')
put(deer(330,expr='joy'),1000,1300,'fawn joy')
put(deer(330,expr='happy',walk=0.25,facing=-1),1380,1300,'fawn walk')
put(deer(330,adult=True),1850,1300,'mother deer')
b,px,py=bell_sprite(200); sheet.alpha_composite(b,(int(2250-px),int(820)))
d=ImageDraw.Draw(sheet); d.text((1200,40),'Character sheet - Snowy, Fawn, Mother Deer',font=F,fill=(40,30,60),anchor='mt')
sheet.convert('RGB').save(__import__('os').environ.get('JOB','.')+'/charsheet.png')

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random, numpy as np, wave, subprocess, os
W,H,FPS=720,1280,24
DUR=58
ROOT=os.path.dirname(__file__)
SER='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SAN='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
fontcache={}
def f(n,b=0):
 k=(n,b)
 if k not in fontcache: fontcache[k]=ImageFont.truetype([SAN,BOLD,SER][b],n,index=2)
 return fontcache[k]
def text(d,pos,s,n=32,fill='#f8e8d5',bold=0,anchor='lt',stroke=0,sfill='#2a1720'):
 d.text(pos,s,font=f(n,bold),fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=sfill)
def path(d,points,fill,outline=None,width=1):
 d.polygon(points,fill=fill)
 if outline:d.line(points+[points[0]],fill=outline,width=width,joint='curve')
def ellipse(d,box,fill,outline=None,width=1):d.ellipse(box,fill=fill,outline=outline,width=width)
def rounded(d,box,r,fill,outline=None,width=1):d.rounded_rectangle(box,r,fill=fill,outline=outline,width=width)
def lin(d,pts,fill,w=1):d.line(pts,fill=fill,width=w,joint='curve')
def mix(a,b,t):return a+(b-a)*t
def ease(t):return 0.5-0.5*math.cos(math.pi*max(0,min(1,t)))
def pulse(s,t,r=.2):return max(0,1-abs(t-s)/r)
def col(c):
 c=c.lstrip('#');return tuple(int(c[i:i+2],16) for i in (0,2,4))
def gradient(top,bottom):
 a=np.array(col(top));b=np.array(col(bottom));m=np.linspace(0,1,H)[:,None,None]; z=(a[None,None,:]*(1-m)+b[None,None,:]*m).astype('uint8')
 return Image.fromarray(np.repeat(z,W,axis=1),'RGB')
def star(d,x,y,r,fill):
 path(d,[(x,y-r),(x+r*.21,y-r*.2),(x+r,y),(x+r*.21,y+r*.2),(x,y+r),(x-r*.21,y+r*.2),(x-r,y),(x-r*.21,y-r*.2)],fill)
def background(theme):
 if theme=='dark':
  im=gradient('0c1220','3c2231');d=ImageDraw.Draw(im)
  for x in range(-40,760,120):
   rounded(d,(x,125,x+88,945),38,'#161b28','#473541',3)
  ellipse(d,(76,117,646,788),'#211c2a','#604035',4)
  path(d,[(0,925),(720,925),(720,1280),(0,1280)],'#251b2b')
  return im
 im=gradient('311b2b','825047');d=ImageDraw.Draw(im)
 # ballroom wall, gilded columns, vaulted windows
 for x in (-75,145,365,585):
  rounded(d,(x,150,x+208,925),98,'#38263c','#d6a65c',4)
  rounded(d,(x+15,166,x+193,912),82,'#263142','#6b5361',3)
  for y in range(282,900,132):lin(d,[(x+17,y),(x+190,y)],'#9b795e',2)
  lin(d,[(x+104,180),(x+104,908)],'#9b795e',2)
  for k in range(7):
   xx=x+30+(k*67)%145; yy=220+(k*97)%610
   ellipse(d,(xx,yy,xx+3,yy+3),'#c5d0cb')
 for x in [30,250,470,690]:
  path(d,[(x-25,145),(x+25,145),(x+18,910),(x-18,910)],'#9b755b','#d3a46c',3)
  for j in [165,195,900,930]:
   rounded(d,(x-30,j,x+30,j+18),5,'#b78b59','#edc57f',2)
 # lower stage, marble floor
 path(d,[(0,930),(720,930),(720,1280),(0,1280)],'#593c41')
 for x in range(-500,1500,180):lin(d,[(360,930),(x,1280)],'#b08367',2)
 for y in (950,990,1050,1130,1230):lin(d,[(0,y),(720,y)],'#9b6a5e',2)
 # chandelier
 lin(d,[(360,0),(360,115)],'#a78151',5)
 ellipse(d,(204,96,516,146),'#705041','#e7c883',4)
 for x in range(224,505,45):
  lin(d,[(x,118),(x,174)],'#b38a5a',3)
  ellipse(d,(x-8,158,x+8,183),'#f6d38b')
  star(d,x,177,8,'#fff1ba')
 # crowd silhouettes, distant left and right
 for xc,y,c in [(42,760,'#423043'),(690,790,'#3b2b3f'),(110,805,'#71454b'),(620,785,'#624149')]:
  ellipse(d,(xc-45,y-60,xc+45,y+30),c)
  rounded(d,(xc-62,y+20,xc+62,y+213),42,c)
 return im
BG={x:background(x) for x in ('gold','dark')}
# [type, skin, dark, fur, clothing, accent]
PALETTES={
 'tao':('#b85a34','#7f372a','#ec8c43','#f4af56','#f3c26d'),
 'ceo':('#a44d31','#542e29','#c96329','#172c3e','#d2b36c'),
 'su':('#b85143','#733647','#e58966','#712a68','#f2a4bf')
}
def actor(kind,t,scale=1,expression='normal',arm='down',talk=False,wet=False):
 # all figures are stylized anthropomorphic orangutans, no tails.
 base=Image.new('RGBA',(420,650));d=ImageDraw.Draw(base)
 s,dark,fur,cloth,acc=PALETTES[kind]
 phase=math.sin(t*3.0); lift=(18+8*phase) if arm in ('up','block','point') else 0
 # shadow below feet
 ellipse(d,(72,594,350,630),(14,9,17,100))
 # trousers or dress
 if kind=='su':
  path(d,[(110,354),(310,354),(368,590),(54,590)],cloth,'#492044',5)
  path(d,[(210,378),(249,592),(299,592)],'#8a3d80')
  path(d,[(148,380),(119,586),(164,586)],'#9e4f96')
 else:
  for x in [137,247]:
   rounded(d,(x-38,390,x+39,574),24,'#263549' if kind=='ceo' else '#846454','#392b30',5)
   ellipse(d,(x-53,549,x+50,605),'#25212c','#17151c',4)
 # shoulders and torso
 if kind=='tao':
  rounded(d,(86,250,333,466),65,'#e99c45','#642f29',5)
  path(d,[(133,303),(290,303),(310,456),(107,456)],'#f2b65b')
  rounded(d,(162,365,257,435),11,'#d58a43','#995a3b',2)
  path(d,[(94,255),(155,255),(196,321),(166,338)],'#fff0c5')
  path(d,[(266,255),(326,255),(254,338),(224,320)],'#fff0c5')
 elif kind=='ceo':
  rounded(d,(66,238,354,483),60,cloth,'#111b28',6)
  path(d,[(156,243),(265,243),(247,452),(174,452)],'#e4d9c9')
  path(d,[(118,245),(168,242),(198,429),(130,383),(166,341),(110,315)],'#25455b','#152a39',3)
  path(d,[(302,245),(252,242),(222,429),(290,383),(254,341),(310,315)],'#25455b','#152a39',3)
  path(d,[(210,279),(232,303),(211,381),(190,303)],'#7f3342')
  for y in (410,441):ellipse(d,(204,y,215,y+11),'#cbaa63')
 elif kind=='su':
  rounded(d,(104,243,318,430),50,cloth,'#502044',5)
  path(d,[(109,280),(205,346),(309,280),(290,400),(130,400)],'#8f4283')
  path(d,[(207,346),(239,374),(207,401),(176,374)],'#df9cb8')
 # long arms, hands on expressive endpoints
 left_end=(45+int(5*phase),420+int(7*phase)) if arm!='up' else (24,280-lift)
 right_end=(373,417+int(9*phase)) if arm=='down' else (375,285-lift) if arm in ('up','point','block') else (342,371)
 for side,end in [(0,left_end),(1,right_end)]:
  x=93 if side==0 else 327
  elbow=(x-43 if side==0 else x+43,350-lift*.25)
  lin(d,[(x,277),elbow,end],dark,61)
  lin(d,[(x,277),elbow,end],fur,48)
  ex,ey=end
  ellipse(d,(ex-26,ey-25,ex+26,ey+29),s,dark,4)
  for k in range(3):lin(d,[(ex-16+k*13,ey+12),(ex-16+k*13,ey+24)],dark,2)
 # fur silhouette and dark flanged facial pads
 # wisps around large orangutan head; distinctive cheek pads
 for a in np.linspace(0,2*math.pi,38,endpoint=False):
  rx=122 if kind=='ceo' else 112; ry=120
  x=210+rx*math.cos(a);y=151+ry*math.sin(a)
  x2=210+(rx+13)*math.cos(a+.035);y2=151+(ry+18)*math.sin(a+.035)
  path(d,[(x-8,y-9),(x+10,y+4),(x2,y2)],fur)
 ellipse(d,(82,31,338,273),fur,dark,5)
 # ears
 for x in [91,330]:
  ellipse(d,(x-17,124,x+17,177),s,dark,3);ellipse(d,(x-8,137,x+8,164),'#6f392d')
 # central facial plate plus bilateral flange
 ellipse(d,(103,72,317,262),dark)
 for x in (144,276):ellipse(d,(x-51,121,x+51,240),s,dark,3)
 ellipse(d,(150,86,270,236),'#ad735b' if kind!='ceo' else '#785143')
 # forehead shades
 ellipse(d,(156,85,264,149),'#ac765d' if kind!='ceo' else '#795747')
 # eyes and eyebrows
 blink=(t%3.7)<.10
 for j,x in enumerate((177,243)):
  if blink and expression not in ('shock','scared'):
   lin(d,[(x-15,149),(x+15,149)],'#3b2428',5)
  else:
   h=18 if expression in ('shock','scared') else 13
   ellipse(d,(x-19,146-h,x+19,146+h),'#fff0d9','#34282a',3)
   ox=5 if kind=='tao' and expression!='scared' else 0
   ellipse(d,(x-8+ox,138,x+8+ox,156),'#392a28')
   ellipse(d,(x-4+ox,139,x+1+ox,144),'#fff4d3')
  if expression in ('anger','determined'):
   yy1,yy2=(125,135) if j==0 else (135,125)
  elif expression in ('shock','scared'): yy1=yy2=115
  else:yy1=yy2=127
  lin(d,[(x-19,yy1),(x+19,yy2)],dark,6)
 # orangutan short broad muzzle and nostrils
 ellipse(d,(174,167,246,219),'#e0ab80' if kind!='ceo' else '#a27b61','#765343',2)
 path(d,[(197,169),(223,169),(233,183),(216,188),(192,182)],'#472c2a')
 ellipse(d,(196,177,203,181),'#231b20')
 ellipse(d,(217,177,224,181),'#231b20')
 if expression in ('shock','scared') or talk and int(t*10)%2==0:
  h=15 if expression in ('shock','scared') else 13
  ellipse(d,(195,198-h/4,225,198+h),'#3c292a','#7e493b',2)
 elif expression in ('sad','anger'):
  d.arc((187,198,233,223),205,335,fill='#472e2c',width=4)
 else:
  d.arc((185,184,235,211),15,165,fill='#422728',width=4)
 # fur eyebrows & tufts / cap / hair
 if kind=='tao':
  path(d,[(119,83),(129,37),(166,14),(246,21),(296,65),(306,99)],'#f3b95d','#9a572e',3)
  path(d,[(126,81),(305,84),(318,105),(134,109)],'#ae6434','#754137',3)
  rounded(d,(180,38,241,77),10,'#f7dfa0')
  text(d,(210,56),'桃',22,'#8e4d35',1,'mm')
  # high visibility delivery uniform patch
  rounded(d,(132,348,176,383),7,'#fff4d5')
  text(d,(154,365),'送',22,'#975e33',1,'mm')
 elif kind=='ceo':
  path(d,[(121,85),(136,36),(196,22),(243,19),(302,54),(310,87),(257,70),(214,82),(177,66)],'#702e28')
  lin(d,[(158,58),(217,39),(267,51)],'#c66b3c',5)
 else:
  path(d,[(105,107),(126,37),(191,16),(267,33),(315,77),(288,115),(247,68),(168,93)],'#9d443c')
  ellipse(d,(270,31,293,54),'#f4bcd1','#ffdcad',2)
  star(d,281,43,16,'#ffe0b6')
  for x in (111,309):ellipse(d,(x-6,220,x+6,243),'#f3ce84')
 # jade pendent
 if kind=='tao':
  lin(d,[(187,276),(210,320),(232,276)],'#613c35',4)
  ellipse(d,(196,309,225,345),'#80bdac','#f5dea0',3)
  d.arc((203,316,220,341),50,280,fill='#e4f8cc',width=3)
  if wet:
   for x,y,r in [(117,328,9),(140,340,14),(177,392,10),(128,410,15),(249,370,5),(197,429,6)]:
    ellipse(d,(x-r,y-r,x+r,y+r*1.6),'#b63a49')
 # fur strands
 for x,y in [(122,68),(131,113),(111,198),(300,193),(284,65),(99,225),(319,220)]:
  lin(d,[(x,y),(x+12,y+18)],PALETTES[kind][2],4)
 return base.resize((int(420*scale),int(650*scale)),Image.Resampling.LANCZOS)
def put(im,who,x,y,s,t,**kw):
 a=actor(who,t,s,**kw); shift=3.4*math.sin(t*3.1+(0 if who=='tao' else 1.4)); im.paste(a,(int(x-a.width/2),int(y-a.height+shift)),a)
def panel(im,t,scene,lines,name,accent='#f2bd75',theme='gold'):
 # editorial upper and captions. dark text panel overlays only last 230 px.
 d=ImageDraw.Draw(im);d.rectangle((0,0,W,88),fill='#241825' if theme!='dark' else '#111421')
 text(d,(40,42),'猩动豪门',31,'#fbdca9',2,'lm')
 text(d,(680,42),'EP.01',24,'#d8b583',1,'rm')
 lin(d,[(40,83),(680,83)],'#ae7961',2)
 d.rectangle((0,1016,W,H),fill='#1b1823' if theme=='dark' else '#261b28')
 rounded(d,(38,1038,38+max(100,len(name)*35+30),1081),20,accent)
 text(d,(38+max(100,len(name)*35+30)/2,1059),name,24,'#291c25',1,'mm')
 for i,line in enumerate(lines):text(d,(45,1100+i*54),line,37,'#fff2dd',1)
 lin(d,[(40,1240),(680,1240)],'#72515c',3)
 lin(d,[(40,1240),(40+640*t/DUR,1240)],accent,4)
 text(d,(40,1256),'原创拟人动画 · 纯属虚构',17,'#bc9da4',0)
def prop_tray(im,x,y,t,spill=False):
 d=ImageDraw.Draw(im);ellipse(d,(x-113,y-18,x+113,y+23),'#cfa381','#422c34',4)
 if not spill:
  path(d,[(x-21,y-99),(x+22,y-99),(x+14,y-9),(x-14,y-9)],'#e4c1b7','#f6e4cc',3)
  path(d,[(x-15,y-80),(x+16,y-80),(x+12,y-14),(x-12,y-14)],'#d63e56')
  lin(d,[(x+4,y-84),(x+20,y-122)],'#fff0d6',4)
 else:
  # falling glass and droplets; animated trajectory
  st=max(0,t-6.2)
  glass=Image.new('RGBA',(75,120));gd=ImageDraw.Draw(glass)
  path(gd,[(15,10),(63,10),(53,100),(25,100)],'#caa7a9','#fde0d5',4)
  g=glass.rotate(35+min(94,st*100),expand=True)
  im.paste(g,(int(x+st*65),int(y-90+st*st*65)),g)
  d=ImageDraw.Draw(im)
  for i in range(15):
   speed=40+i*12
   xx=x+(i-7)*14+st*speed*.41; yy=y-80+(i%5)*8+(-130+speed*.25)*st+st*st*108
   r=3+i%5
   ellipse(d,(xx-r,yy-r,xx+r,yy+r),'#d74960')
def jade(d,x,y,r):
 ellipse(d,(x-r,y-r,x+r,y+r),'#a5ceaf','#f3d89b',9)
 ellipse(d,(x-r*.73,y-r*.73,x+r*.73,y+r*.73),'#659f87','#c2e2be',3)
 d.arc((x-r*.45,y-r*.48,x+r*.45,y+r*.48),-30,230,fill='#ffe1a0',width=max(3,int(r*.15)))
 # diamond speck
 star(d,x-r*.45,y-r*.58,r*.12,'#eff9da')
def docs(im,x,y,scale=1,stamp=False):
 d=ImageDraw.Draw(im);w=340*scale;h=215*scale
 rounded(d,(x-w/2,y-h/2,x+w/2,y+h/2),int(12*scale),'#f8e4bb','#cfa565',5)
 text(d,(x,y-h*.35),'猩氏财团',int(34*scale),'#523229',2,'mm')
 lin(d,[(x-w*.37,y-h*.17),(x+w*.37,y-h*.17)],'#bc996a',3)
 text(d,(x,y-h*.04),'法定继承文件',int(27*scale),'#70483b',1,'mm')
 text(d,(x,y+h*.14),'继承人：桃桃',int(26*scale),'#714d3c',1,'mm')
 if stamp:
  ellipse(d,(x+w*.14,y+h*.05,x+w*.40,y+h*.46),None,'#9b343e',5)
  text(d,(x+w*.27,y+h*.26),'100%',int(20*scale),'#9b343e',1,'mm')
def title_overlay(im,t):
 d=ImageDraw.Draw(im)
 rounded(d,(55,174,665,373),20,'#2e2031','#bd8d65',3)
 text(d,(360,211),'第一集',26,'#e5ab79',1,'mm')
 text(d,(360,279),'外卖妹竟是',55,'#fff3d8',2,'mm')
 text(d,(360,339),'首富夫人！',55,'#f1b36e',2,'mm')
def sparkles(im,t,pts):
 d=ImageDraw.Draw(im)
 for i,(x,y) in enumerate(pts):
  r=7+8*(.5+.5*math.sin(t*4+i))
  star(d,x,y,r,'#fff0a5')
def frame(t):
 theme='dark' if t>=48 else 'gold'
 im=BG[theme].copy();d=ImageDraw.Draw(im)
 bob=4*math.sin(t*3)
 # scene 1, entrance
 if t<4:
  x=220+120*ease(t/2.6);s=.93
  put(im,'tao',x,986+bob,s,t,expression='normal',arm='up',talk=True)
  prop_tray(im,x+112,730,t)
  title_overlay(im,t)
  panel(im,t,1,['我只是送一杯果汁，','怎么成了首富夫人？'],'桃桃心声')
 # villain spills juice
 elif t<10:
  sub=t-4
  put(im,'tao',245-25*ease(sub/4),995,1.06,t,expression='sad' if t>=6.4 else 'normal',arm='down',talk=t>7.5,wet=t>6.4)
  put(im,'su',533-60*ease(sub/2),984,1.06,t,expression='anger',arm='point' if t>=5.2 else 'down',talk=t<7.5)
  if t<6.25:prop_tray(im,303,731,t)
  elif t<7.8:prop_tray(im,303,731,t,True)
  if t<7.5:panel(im,t,2,['一个送外卖的，','也配进冷家的宴会？'],'苏绯','#eab0d0')
  else:panel(im,t,2,['这杯……','要扣我三天工资！'],'桃桃')
 # door opens / CEO
 elif t<16:
  a=ease((t-10)/1.2)
  # gold door opens
  d=ImageDraw.Draw(im);rounded(d,(55,130,665,950),44,'#39252e','#efca84',5)
  for sign in [-1,1]:
   x=360+sign*135*(1+a)
   rounded(d,(x-133*(1-a*.45),170,x+133*(1-a*.45),940),20,'#744b3d','#e2b779',5)
  glow=Image.new('RGBA',(W,H));g=ImageDraw.Draw(glow);path(g,[(275,120),(445,120),(690,1018),(30,1018)],(255,217,140,40));im=Image.alpha_composite(im.convert('RGBA'),glow).convert('RGB')
  put(im,'ceo',360,1000,1.10+.14*ease((t-11)/3),t,expression='determined',arm='block' if t>12.8 else 'down',talk=t>11.5)
  sparkles(im,t,[(176,278),(521,259),(620,380)])
  panel(im,t,3,['住手。','谁准你碰我的未婚妻？'],'冷焰','#d9bd83')
 # two shot
 elif t<22:
  put(im,'tao',205,1004,.99,t,expression='shock',arm='down',talk=t<18.4,wet=True)
  put(im,'ceo',517,1003,1.15,t,expression='normal',arm='up',talk=t>=18.4)
  if t<18.4:panel(im,t,4,['冷总，','您认识我？'],'桃桃')
  else:panel(im,t,4,['我找了你……','整整二十年。'],'冷焰','#d9bd83')
 # reveal pendant
 elif t<28:
  d=ImageDraw.Draw(im)
  # pendant insert on black velvet
  rounded(d,(118,190,602,926),60,'#231e2e','#b09265',5)
  for y in range(228,900,50):lin(d,[(134,y),(585,y+4)],'#30263a',2)
  lin(d,[(270,223),(360,511),(450,223)],'#c79a69',6)
  r=98+10*ease((t-22)/1.2)
  jade(d,360,604,r);sparkles(im,t,[(216,510),(513,548),(474,683),(242,732)])
  text(d,(360,797),'猩氏失踪千金的信物',29,'#fbe4be',1,'mm')
  panel(im,t,5,['这块玉，是猩氏失踪','千金唯一的信物。'],'冷焰','#d9bd83')
 # rival angry / reaches
 elif t<34:
  put(im,'tao',190-24*ease((t-29)/2),1004,1.02,t,expression='scared',arm='up',wet=True)
  put(im,'su',515-28*ease((t-29)/2),1005,1.15,t,expression='anger',arm='point',talk=True)
  d=ImageDraw.Draw(im)
  if t>29.2:
   for i in range(3):lin(d,[(374+i*13,467+i*17),(432+i*9,455+i*12)],'#f1b7b7',5)
  panel(im,t,6,['假的！她连一根','香蕉都买不起！'],'苏绯','#eab0d0')
 # ownership reveal
 elif t<41:
  put(im,'ceo',480,1006,1.12,t,expression='determined',arm='up',talk=t<39.0)
  put(im,'tao',185,1004,.93,t,expression='shock',arm='down',wet=True)
  docs(im,363,581+.5*bob,1.02,stamp=t>=36.1)
  if t>=36.1:sparkles(im,t,[(142,331),(579,382),(632,684),(106,748)])
  if t<39.0:panel(im,t,7,['这庄园、三座香蕉矿……','全是她的。'],'冷焰','#d9bd83')
  else:panel(im,t,7,['什——么？！','（苏绯当场石化）'],'苏绯','#eab0d0')
 # silly calm heroine
 elif t<47:
  put(im,'tao',218,1003,1.09,t,expression='normal',arm='up',talk=t<44.5,wet=True)
  put(im,'ceo',520,1002,1.10,t,expression='normal',arm='up',talk=t>=44.5)
  d=ImageDraw.Draw(im);rounded(d,(82,763,247,952),15,'#dcad77','#624239',4)
  d.arc((124,708,206,798),180,360,fill='#69452f',width=8)
  text(d,(164,845),'猩猩外卖',25,'#754b31',1,'mm')
  if t>=44.5:
   for i in range(5):star(d,140+i*110,336+8*math.sin(t*3+i),32,'#fce098')
  if t<44.5:panel(im,t,8,['可我只想送完这单，','拿个五星好评。'],'桃桃')
  else:panel(im,t,8,['从今天起，','整个庄园都给你五星。'],'冷焰','#d9bd83')
 # phone ominous
 elif t<53:
  put(im,'tao',360,998,1.18,t,expression='scared',arm='up',talk=False,wet=True)
  shake=7*math.sin(t*34)
  d=ImageDraw.Draw(im);rounded(d,(215+shake,425,505+shake,758),24,'#101b28','#b1897e',6)
  rounded(d,(228+shake,445,492+shake,736),17,'#223341')
  text(d,(360+shake,506),'未知来电',32,'#bfd8d7',1,'mm')
  ellipse(d,(313+shake,574,407+shake,668),'#ae4653')
  text(d,(360+shake,619),'接听',25,'#fff2df',1,'mm')
  panel(im,t,9,['快跑！冷焰……','三年前就死了！'],'神秘来电','#ee8894',theme)
 # CEO sinister
 elif t<56:
  put(im,'ceo',360,1135,1.70,t,expression='normal',arm='down',talk=True)
  overlay=Image.new('RGBA',(W,H));od=ImageDraw.Draw(overlay);path(od,[(385,90),(720,90),(720,1040),(385,1040)],(8,10,18,98));im=Image.alpha_composite(im.convert('RGBA'),overlay).convert('RGB')
  d=ImageDraw.Draw(im)
  star(d,416,1135-650*1.7+146*1.7,11+3*math.sin(t*5),'#ff5f6a')
  panel(im,t,10,['终于……','等到你了。'],'冷焰','#ef8a95',theme)
 else:
  im=gradient('120e1b','332033');d=ImageDraw.Draw(im)
  # ghost jade motif and big end cliffhanger
  jade(d,360,367,76)
  text(d,(360,580),'未 婚 夫',57,'#f4ce9d',2,'mm')
  text(d,(360,666),'到底是谁？',60,'#ffe7cb',2,'mm')
  lin(d,[(130,738),(590,738)],'#966476',3)
  text(d,(360,813),'未完待续',35,'#e7949f',1,'mm')
  text(d,(360,1078),'《猩动豪门》 EP.01 完',28,'#e0b1a8',1,'mm')
 # A small camera push-in on dialogue shots, limited to the stage, never on captions.
 if t<56 and not 0<=t<4:
  cuts=[4,10,16,22,28,34,41,47,53]
  st=max(v for v in cuts if v<=t)
  frac=min((t-st)/6,1)
  z=1+.047*ease(frac)
  stage=im.crop((0,88,W,1016))
  w,h=stage.size; nw,nh=round(w/z),round(h/z)
  cx=w/2+math.sin(frac*math.pi)*4
  cy=h/2
  stage=stage.crop((int(cx-nw/2),int(cy-nh/2),int(cx+nw/2),int(cy+nh/2))).resize((W,928),Image.Resampling.BICUBIC)
  im.paste(stage,(0,88))
 return im
def audio():
 # Original foley, not music: designed room ambience, thumps, glass+splash, phone buzz and heartbeat.
 sr=48000; n=int(DUR*sr); rng=np.random.default_rng(6); a=np.zeros(n,dtype=np.float64)
 noise=rng.normal(0,1,n)
 a+=.006*noise
 def add(start,y):
  m=int(start*sr); k=min(len(y),n-m)
  if k>0:a[m:m+k]+=y[:k]
 def decay(sec,freq,amp,damp=7):
  x=np.arange(int(sec*sr))/sr
  return amp*np.sin(2*np.pi*freq*x)*np.exp(-x*damp)
 def thump(start,amp=.13):
  x=np.arange(int(.3*sr))/sr
  add(start,amp*np.sin(2*np.pi*(80*x-90*x*x))*np.exp(-18*x))
 # footsteps, invitation door chime, cup clash aperiodic metallic impacts
 for st in [.45,1.15,1.88,4.6,5.0,11.2,11.8,12.45,28.4,29.0,29.5]:thump(st,.085)
 for st in [2.8,6.25]:
  x=np.arange(int(.65*sr))/sr
  add(st,.09*(np.sin(2*np.pi*643*x)+.6*np.sin(2*np.pi*1011*x)+.4*np.sin(2*np.pi*1889*x))*np.exp(-14*x))
 x=np.arange(int(.8*sr))/sr
 add(6.28,.11*rng.normal(size=len(x))*np.exp(-7*x)*(0.5+.5*np.sin(2*np.pi*15*x)**2))
 thump(10.1,.26);thump(10.32,.14)
 for st in [16.65,18.1,20.0,47.8,49.2,50.5,51.5,53.2,54.1,55.2]:
  thump(st,.16);thump(st+.18,.10)
 add(23.5,decay(.65,1217,.13,10));add(23.53,decay(.55,1979,.052,11))
 thump(36.1,.24);add(36.1,decay(.12,430,.05,25))
 for st in [44.6,45]:
  add(st,decay(.15,1400,.095,14));add(st+.09,decay(.2,2050,.075,15))
 for st in [47.15,47.8,48.45,49.1]:
  x=np.arange(int(.43*sr))/sr
  add(st,.09*np.sin(2*np.pi*125*x)*(0.5+.5*np.sin(2*np.pi*8*x))*np.hanning(len(x)))
 # power off ambience quickly, dramatic low mechanical noise (not music)
 x=np.arange(int(7.4*sr))/sr
 add(48,.045*np.sin(2*np.pi*(44*x+0.7*x*x))*np.exp(-x*.4))
 a=np.clip(a,-.93,.93); pcm=(a*32767).astype('<i2')
 with wave.open(os.path.join(ROOT,'foley.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm.tobytes())
def main():
 import sys
 if '--sample' in sys.argv:
  for i,t in enumerate([1.5,5.8,8.2,14.1,19,25.2,30.8,37.5,45.5,49.6,54.5,57.1]):frame(t).save(os.path.join(ROOT,f'frame{i:02}.png'))
  return
 audio()
 out=os.path.join(ROOT,'猩动豪门_EP01.mp4')
 cmd=['ffmpeg','-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',os.path.join(ROOT,'foley.wav'),'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-af','volume=6dB','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',out]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(DUR*FPS):
  p.stdin.write(frame(i/FPS).convert('RGB').tobytes())
  if i%(FPS*10)==0: print('render',i/FPS,flush=True)
 p.stdin.close()
 if p.wait()!=0:raise RuntimeError('render failed')
 print(out,flush=True)
if __name__=='__main__':main()

import sys,os; sys.path.insert(0,'/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad/thumbs')
from episodes import EPS
from ifstyle import *
P={'ep1-ancient-rome':(('9 DAYS','TO FIRE.'),'smug',(255,140,60)),'ep2-titanic':(('NOT','TONIGHT.'),'smug',(120,190,255)),'ep3-black-death':(("IT'S THE",'FLEAS.'),'smug',(255,170,80)),
'ep4-pompeii':(('I SAW IT','COMING.'),'smug',(255,140,60)),'ep5-antarctica':(('NOBODY','DIES.'),'smug',(140,210,255)),'ep6-castle':(('THE PEAS','KNEW.'),'smug',(255,190,90)),
'ep7-apollo13':(('TAPE','FIXES IT.'),'smug',(120,190,255)),'ep8-dunkirk':(('300,000.','ONE BEACH.'),'shock',(255,140,60)),'ep9-egypt':(('JUST ADD','WATER.'),'smug',(255,190,90)),'ep10-thermopylae':(('THIS','PASS.'),'smug',(255,170,80))}
DATES={'ep1-ancient-rome':'64 AD','ep2-titanic':'1912','ep3-black-death':'1347','ep4-pompeii':'79 AD','ep5-antarctica':'1914','ep6-castle':'1203','ep7-apollo13':'1970','ep8-dunkirk':'1940','ep9-egypt':'2560 BC','ep10-thermopylae':'480 BC'}
def cfg(i,k):
    e=dict(EPS[k]); e['punch'],e['expr'],e['rim']=P[k]; e['tag']=f'EP {i+1}  ·  {DATES[k]}'; e.pop('cx',None); return e
if __name__=='__main__':
    out='/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad/thumbs/ifv/'
    tiles=[]
    for i,k in enumerate(EPS):
        t=make(cfg(i,k)); t.save(out+k+'.jpg',quality=93); tiles.append(t)
    e=cfg(3,'ep4-pompeii'); e['vfocus']=0.28; make(e,vertical=True).save(out+'short-cover-sample.jpg',quality=92)
    tw,th=400,225; pad=18; cols=4; rows=3
    B=Image.new('RGB',(pad+cols*(tw+pad),pad+rows*(th+pad)),(15,15,15))
    for i,t in enumerate(tiles):
        m=Image.new('L',(tw,th),0); ImageDraw.Draw(m).rounded_rectangle((0,0,tw,th),radius=14,fill=255)
        B.paste(t.resize((tw,th),Image.LANCZOS),(pad+(i%cols)*(tw+pad),pad+(i//cols)*(th+pad)),m)
    B.save(out+'channel-grid.jpg',quality=90)
    a=Image.open(out+'ep4-pompeii.jpg'); b=Image.open(out+'short-cover-sample.jpg').resize((405,720))
    S=Image.new('RGB',(1705,720),(15,15,15)); S.paste(a,(0,0)); S.paste(b,(1300,0)); S.save(out+'pompeii-long-and-short.jpg',quality=90)
    print('ok')

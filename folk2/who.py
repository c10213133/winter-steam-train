# Jobs, hair, hands and who may wear what. Nothing here is heavy.
HAIR=['bob','lob','long','wavy','bun','tail','short','side','messy','curly','perm','thin','cap','kid','tails']
HANDS=['relax','cup','cam','phone','flat','rod','hold']
ALIAS=dict(pim='kwan',june='lena',tom='hugo',olof='hugo',anan='arthit',sak='arthit',niran='sun',leo='mimi',low='bun',pony='tail',grey='perm',fade='short',puffs='tails',peak='cap',ranger='side',bald='thin')
FACE_MORE=dict(yai=dict(size=[1.02,.94],stoop=.7),ta=dict(size=[.97,.965],stoop=.8),edith=dict(size=[1.05,.985],stoop=.35),orn=dict(size=[1.03,.975]),hugo=dict(size=[1.05,1.045]),mateo=dict(size=[1.,1.02]),lena=dict(size=[.98,1.035]),wichai=dict(size=[1.06,.99],stoop=.2),arthit=dict(size=[1.01,1.0]),sun=dict(size=[1.04,.985]),jit=dict(size=[.96,1.02]))
FACES_=dict(w=['mei','kwan','jit','orn','lena','nan'],m=['krit','sun','arthit','hugo','mateo'],c=['mimi'])
HAIRS_=dict(w=['bob','lob','long','wavy','bun','tail'],m=['short','side','messy','curly'],c=['kid','tails'])
DARK=['#1c1512','#241a15','#2e2019','#17120f']; COAT=['#a98a63','#31363f','#6d6f73','#7a3f38','#4d5a49','#c4b59b']; SC=['#74303a','#c9bda3','#3e5068','#8a6a3a']
def J(body,act='idle',hands=('relax','relax'),props=(),**k): return dict(body=body,act=act,hands=list(hands),props=list(props),hairc=DARK,**k)
JOBS_=dict(
 coatlady=J(['coatw'],tint=dict(shirt=COAT,pants=['#23222a','#2b2a2c'],accent=SC,trim='#cfc6b4',hair=DARK)),
 coatman=J(['coatm'],tint=dict(shirt=['#2a303c','#4c4a46','#8a7050','#343a35'],pants=['#24262c','#2f2d2b'],accent=SC,trim=['#7d7a73','#a89a80','#39424f'],hair=DARK)),
 hoodie=J(['puffm'],tint=dict(shirt=['#333b47','#5b6470','#6b3a30','#3f4d42','#22252b'],pants=['#3a4352','#2a2f3a'],hair=DARK)),
 puffgirl=J(['puffw'],tint=dict(shirt=['#b9ad98','#7c3b45','#5f7486','#2d3038'],pants=['#3a4352','#2a2f3a'],hair=DARK)),
 kid=J(['kid'],tint=dict(shirt=['#b5482f','#2f5d86','#c08a2a'],pants=['#3c4452'],hair=DARK)),
 knitlady=J(['knitw'],tint=dict(shirt=['#c9bda6','#7a4048','#55697a','#5b6a50'],pants=['#4a4038','#2d3240','#5a4a44'],hair=DARK)),
 knitman=J(['knitm'],tint=dict(shirt=['#3f4f63','#7b7466','#5c3b34','#46543f'],pants=['#2c303a','#4c4338'],trim=['#c9d0d8','#d8d2c4'],hair=DARK)),
 blazer=J(['rail'],tint=dict(shirt='#23262f',pants='#20232b',accent='#262a36',hair=DARK,hat='#23262f')),
 barista=J(['seller'],'desk',lift=.10,tint=dict(shirt='#7a3a44',pants='#2b2f3a',accent='#262a33',hair=DARK)),
 folk=dict(of=['coatlady','coatman','hoodie','knitlady']))

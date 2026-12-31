# outfits: colours, cloth and tailoring of each character (1851, English coast)
def F(*a,**k):
    def g():
        import clothes as C
        return C.fabric(*a,**k)
    return g
def K(*a):
    def g():
        import clothes as C
        return C.knit(*a)
    return g
lin=F('linen',(.58,.51,.40),(.74,.68,.56),1500,.9,.35,.2,'plain')
lace=lambda:F('lace',(.66,.61,.52),(.82,.77,.68),1700,.85,.35,.2,'plain')
OUT=dict(
 w1=dict(kind='vest',fab=dict(shirt=lin,vest=F('tweed',(.085,.055,.032),(.165,.110,.065),800,.92,.6,.35,pat='tweed',c3=[(.045,.030,.020),(.34,.20,.08),(.10,.13,.13)]),trousers=F('moleskin',(.050,.044,.038),(.105,.092,.078),900,.92,.5,.35),kerchief=F('kerchief',(.012,.022,.048),(.030,.052,.10),1300,.8,.5,.35,'plain',pat='sprig',c3=[(.40,.38,.32),(.40,.38,.32)]))),
 w2=dict(kind='jacket',fab=dict(shirt=lin,vest=F('vestwool',(.110,.075,.040),(.200,.145,.080),800,.92,.5,.3,pat='tweed',c3=[(.060,.038,.020),(.34,.22,.10),(.09,.10,.07)]),jacket=F('pilot',(.014,.021,.040),(.050,.066,.105),520,.95,.95,.50,pat='tweed',c3=[(.010,.014,.026),(.11,.13,.18),(.035,.028,.030)]),trousers=F('canvas',(.150,.120,.085),(.250,.205,.150),900,.92,.5,.2),kerchief=F('kerchief',(.16,.022,.018),(.29,.050,.036),1300,.8,.5,.35,'plain'))),
 w3=dict(kind='gansey',fab=dict(shirt=lin,gansey=K('gansey',(.014,.030,.062),(.050,.085,.140)),vest=lin,trousers=F('moleskin',(.060,.045,.032),(.125,.095,.068),900,.92,.5,.35),kerchief=F('kerchief',(.26,.075,.020),(.42,.150,.045),1300,.8,.5,.35,'plain'))),
 i1=dict(kind='dress',shawl=True,brooch=True,sleeve=.012,pleats=34,_K=52,_n=168,cameo=(.58,.50,.42),fab=dict(bodice=F('teal',(.012,.050,.056),(.034,.105,.112),1100,.72,.45,.45,bands=[(.115,.135,(.010,.024,.028)),(.155,.163,(.010,.024,.028))]),collar=lace(),shawl=F('shawl',(.27,.085,.035),(.40,.150,.065),700,.95,.6,.5,pat='plaid',c3=[(.050,.035,.040),(.62,.46,.24),(.030,.090,.095)]))),
 i2=dict(kind='dress',apron=True,brooch=True,sleeve=.022,pleats=26,collarw=1.2,scallop=.0025,nsc=40,cameo=(.10,.22,.24),fab=dict(bodice=F('rose',(.185,.060,.052),(.300,.115,.095),1100,.82,.40,.25,pat='sprig',c3=[(.62,.44,.34),(.72,.55,.26)]),collar=lace(),apron=F('apron',(.60,.55,.46),(.78,.73,.64),1400,.88,.4,.2,'plain'))),
 i3=dict(kind='dress',brooch=True,sleeve=.018,pleats=40,collarw=.85,scallop=.005,nsc=22,cameo=(.02,.03,.06),fab=dict(bodice=F('indigo',(.016,.030,.085),(.060,.092,.190),620,.80,.75,.55,pat='tweed',c3=[(.012,.020,.055),(.13,.17,.29),(.03,.045,.10)]),skirt=F('indigoskirt',(.016,.030,.085),(.060,.092,.190),620,.80,.75,.55,pat='tweed',c3=[(.012,.020,.055),(.13,.17,.29),(.03,.045,.10)],bands=[(.10,.150,(.008,.009,.018)),(.175,.190,(.008,.009,.018)),(.215,.222,(.008,.009,.018))]),band=F('velvet',(.007,.008,.016),(.016,.018,.032),1500,.7,.2,.9),collar=lace())))

# the owner, Dec 29: Ina C wears Ina A's green dress and plaid shawl, in a visible woven wool
TW=[(.010,.034,.038),(.085,.20,.205),(.05,.035,.03)]
_g=lambda n,**k:F(n,(.012,.052,.056),(.040,.120,.122),620,.82,.75,.50,pat='tweed',c3=TW,**k)
OUT['i3']=dict(OUT['i1'],nsc=OUT['i3']['nsc'],scallop=.004,fab=dict(OUT['i1']['fab'],bodice=_g('teal'),skirt=_g('tealskirt',bands=[(.115,.150,(.008,.020,.023)),(.172,.182,(.008,.020,.023))])))

# The approved asset-first cast. Will: navy frock coat, waistcoat, cravat. Ina: deep green wool dress, cream collar, warm brown shawl.
OUT['w5']=dict(kind='frock',fab=dict(shirt=F('fineshirt',(.66,.61,.52),(.80,.75,.66),1600,.88,.3,.2,'plain'),vest=F('brocade',(.125,.085,.042),(.215,.155,.082),800,.72,.45,.30,pat='tweed',c3=[(.070,.045,.022),(.34,.24,.11),(.10,.085,.05)]),jacket=F('broadcloth',(.012,.019,.038),(.040,.055,.092),900,.88,.55,.55,pat='tweed',c3=[(.010,.015,.028),(.075,.092,.135),(.022,.026,.040)]),trousers=F('greywool',(.060,.054,.048),(.125,.112,.098),900,.92,.5,.25),kerchief=F('cravat',(.115,.014,.018),(.235,.036,.040),1500,.42,.35,.55,'plain')))
_h=lambda n,**k:F(n,(.008,.046,.040),(.030,.112,.096),700,.74,.60,.60,pat='tweed',c3=[(.007,.030,.027),(.065,.175,.150),(.020,.050,.040)],**k)
OUT['i5']=dict(OUT['i1'],collarw=.8,shl=.335,sht=.125,waist=1.165,ease=.95,hip=.34,hipu=.14,nsc=24,scallop=.0,cameo=(.60,.52,.42),fab=dict(bodice=_h('green'),skirt=_h('greenskirt',bands=[(.120,.150,(.005,.016,.015)),(.170,.179,(.005,.016,.015)),(.196,.201,(.005,.016,.015))]),band=F('velvet5',(.004,.014,.013),(.012,.032,.029),1500,.7,.2,.9),collar=F('creamlace',(.70,.62,.49),(.84,.77,.64),1700,.85,.35,.2,'plain'),shawl=F('brownshawl',(.120,.058,.026),(.225,.120,.058),700,.95,.6,.55,pat='plaid',c3=[(.055,.028,.016),(.44,.29,.14),(.075,.040,.024)])))

# the owner's outfit picture (Dec 29, 10:42 PM): navy double-breasted wool coat, brown tweed waistcoat with watch chain, burgundy cravat, high cream collar, dark wool trousers
OUT['w5']=dict(kind='frock',fab=dict(shirt=F('creamlinen',(.58,.52,.41),(.74,.68,.56),1500,.88,.35,.2,'plain'),vest=F('browntweed',(.070,.040,.020),(.175,.110,.058),520,.88,.75,.35,pat='tweed',c3=[(.030,.018,.010),(.33,.22,.11),(.10,.055,.026)]),jacket=F('navywool',(.0085,.0090,.024),(.030,.032,.066),620,.94,.80,.62,pat='tweed',c3=[(.006,.006,.016),(.080,.080,.135),(.030,.020,.045)]),trousers=F('darkwool',(.026,.021,.018),(.070,.058,.049),700,.93,.6,.28,pat='tweed',c3=[(.016,.013,.011),(.115,.098,.080),(.04,.03,.026)]),kerchief=F('burgundy',(.075,.010,.018),(.165,.026,.040),1300,.46,.35,.60,'plain')))

# Ina: fitted teal dress with a pointed waist, horn buttons, cream lace collar, embroidered cuffs, rust-brown fringed shawl worn low
OUT['i5']=dict(OUT['i1'],v=7,brooch=False,_K=52,_n=210,collarw=.95,waist=1.165,ease=.90,hip=.34,hipu=.14,nsc=30,scallop=.0045,pleats=0,sleeve=.008,fab=dict(bodice=_g('teal7'),skirt=_g('teal7skirt',bands=[(.150,.153,(.006,.026,.028))]),collar=lace(),shawl=F('rustshawl',(.105,.034,.013),(.235,.088,.036),560,.95,.85,.60,pat='tweed',c3=[(.055,.016,.007),(.36,.150,.062),(.11,.050,.028)])))

# the owner's close-ups (Dec 29, 11:36 PM): cloth you can see. Woven materials from weave.py
def V(*a,**k):
    def g():
        import weave
        return weave.make(*a,**k)
    return g
_c=V('creamcotton','linen',(.52,.45,.34),(.74,.67,.53))
OUT['w5']=dict(kind='frock',v=7,fab=dict(shirt=_c,
 vest=V('tweedvest','tweed',(.034,.018,.009),(.128,.072,.034),flecks=(((.260,.160,.078),.78,520,.75),((.016,.009,.006),.70,480,.8),((.150,.055,.022),.86,430,.6))),
 jacket=V('navywool7','wool',(.0052,.0056,.0150),(.0230,.0235,.0500),flecks=(((.070,.066,.120),.86,560,.5),((.045,.022,.040),.82,430,.45),((.003,.003,.008),.72,380,.7))),
 trousers=V('suiting7','suiting',(.015,.0115,.0095),(.058,.046,.037),flecks=(((.170,.140,.108),.86,460,.6),((.012,.010,.009),.76,380,.6))),
 kerchief=V('burgundy7','silk',(.040,.006,.011),(.092,.015,.024))))
_t=lambda n,**k:V(n,'linen',(.0065,.030,.033),(.026,.078,.079),**k)
OUT['i5']=dict(OUT['i5'],v=7,stole=False,_n=168,sleeve=.003,shl=.345,sht=.085,brooch=True,cameo=(.45,.33,.20),fab=dict(bodice=_t('tealweave'),skirt=_t('tealskirt7',stitch=(.232,.238)),collar=V('lace7','lace',(.62,.53,.40),(.80,.72,.58)),shawl=V('paisley7','paisley',(.120,.040,.015),(.250,.096,.038),flecks=((.045,.018,.012),(.40,.20,.085),(.085,.065,.050)))))

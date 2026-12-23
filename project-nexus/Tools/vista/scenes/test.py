from folk import *

@shot('test_dorf', 1600, 900)
def test_dorf():
    basics(); town_mats(); folk_mats(); mat('grass','ground','55702c','7a6242','8a8478',k=(.6,1,.1),scale=.3)
    s=Scene(); s.add('cobble',box(60,.1,60,(0,-.1,0)))
    s.place(house(0,lit=.3),T((-9,0,16),200)); s.place(house(1,8,7,3,shop=True,lit=.3,wall=(.95,.8,.6)),T((0,0,18),180)); s.place(house(2,6.5,8,2,wall=(.85,.9,.8)),T((9,0,15),160)); s.place(stall(1),T((-4.5,0,9),190)); s.place(stall(2,col=(.2,.35,.5),goods=1),T((5,0,9),170)); s.place(well(),T((0,0,10))); s.place(cart(),T((9.5,0,7.5),60)); s.place(lamppost(),T((2.6,0,8))); s.place(barrel(),T((-7.5,0,8)))
    for k,(kd,p,t) in enumerate((('wanderer','walk',.1),('mage','idle',0),('knight','idle_hero',0),('villager','talk',1),('ranger','walk',.4),('monk','idle',2),('villager','walk',.2))): s.place(dressed(kd,p,t,seed=k),T((-3.6+k*1.2,0,3.4),165 if k%2 else 10))
    s.place(quadruped('horse'),T((-6.4,0,6),70),tint=(.45,.28,.16)); s.place(quadruped('deer'),T((6.6,0,4.6),-60),tint=(.6,.4,.25)); s.place(golem(),T((-11,0,9),150))
    s.light(sunD=sun(150,42),sunC=(7.5,6.6,5.3),c0=(900,2200,.5,1500),c0b=(.004,.12,0,1)); s.look((0,1.7,-3.6),(0,2.,12),48)
    mat('rockgrey','rock','8f8a80','6b665c','55682c',k=(.5,.5,.55,.8),scale=1.2,bump=1.3)
    return s

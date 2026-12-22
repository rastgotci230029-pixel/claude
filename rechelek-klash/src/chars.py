from wear import *
DN=.62
CH={
 'elder':lambda:Char('elder',OLD(),walk,'elder',(0,181)),
 'dad':lambda:Char('dad',DAD(),lambda r,f:govend(r,f,DN),'man',(0,181)),
 'manb':lambda:Char('manb',MAN2(),lambda r,f:govend(r,f,DN,.85),'man',(0,181)),
 'leader':lambda:Char('leader',MAN2(),lambda r,f:govend(r,f,DN,.9,0,True),'leader',(0,181)),
 'woman':lambda:Char('woman',WOMAN(),lambda r,f:govend(r,f,DN,.7),'woman',(0,181)),
}

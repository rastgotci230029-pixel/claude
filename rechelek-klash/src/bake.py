import sys; sys.path.insert(0,'src'); from wear import *; from chars import *; from wed import CAST
n=sys.argv[1]; C={**CH,**CAST}; C[n]().bake(sys.argv[2:] or None)

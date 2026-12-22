import sys; sys.path.insert(0,'src'); from wear import *; from chars import *
n=sys.argv[1]; CH[n]().bake(sys.argv[2:] or None)

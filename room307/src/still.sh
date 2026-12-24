# st.sh name times... -> build/still_name.jpg
n=$1; e=$2; shift 2; sed "s#build/still.jpg#build/still_$n.jpg#" src/render.mjs > src/r_$n.mjs; node src/r_$n.mjs $e still $@ 2>&1 | grep -E "Error|at " | head -5; rm -f src/r_$n.mjs

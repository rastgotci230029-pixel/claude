cd "$(dirname "$0")/.."; . /home/user/venv/bin/activate; export OMP_NUM_THREADS=1
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c 'python src/bake.py {} > caches/{}.log 2>&1'

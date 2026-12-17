# every check on the built track, one after another
[ -n "$V" ] || { echo "V is not set: run  set -a; . data/env.sh; set +a  first"; exit 1; }
for s in 05d_decks 05e_walls 05b_bumps 05f_racecar 05g_truth; do echo "== $s"; "$V" scripts/$s.py ${1:-build/final/west_lafayette}; done; echo "== 05_check"; "$V" scripts/05_check.py ${1:-build/final/west_lafayette} | grep -vE "AC_[PS]|drew"
echo "== 05n_buildings"; "$V" scripts/05n_buildings.py ${1:-build/final/west_lafayette}
echo "== 05h_solid"; "$V" scripts/05h_solid.py
echo "== 05m_trees"; "$V" scripts/05m_trees.py ${1:-build/final/west_lafayette}
echo "== 05q_ai"; "$V" scripts/05q_ai.py ${1:-build/final/west_lafayette}

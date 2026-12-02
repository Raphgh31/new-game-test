import sys
from heros import pose
from apercu import apercu
S="/tmp/claude-0/-home-user-new-game-test/7d0aedb3-2c08-52ba-a328-29828914b9f8/scratchpad/"
ts=[pose(n) for n in ["face","tq","profil","dos"]]
for t in ts: print(t.boite())
apercu(ts, S+sys.argv[1], k=6)

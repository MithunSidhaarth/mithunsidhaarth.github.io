# shipimg.sh VERSION "message": push only pictures and the engine (page code untouched)
set -e
R=/home/claude/mithunsidhaarth.github.io; cd $R; git checkout -q v3; git fetch -q --depth=20 origin main; git merge -q --no-edit origin/main 2>&1 | tail -1 || true
rm -rf v3/img; cp -r /home/claude/site4/img v3/img
VER=$1 python3 - <<'P'
import re,os
R='/home/claude/mithunsidhaarth.github.io/'; t=open('/home/claude/site4/gl.js').read(); open(R+'v3/gl.js','w').write(re.sub(r"(?<![\w/.])img/","/v3/img/",t)); h=open(R+'index.html').read(); open(R+'index.html','w').write(re.sub(r'(/v3/\w+\.(?:js|css))\?v=\d+',r'\1?v='+os.environ['VER'],h))
P
git add -A; git commit -q -m "$2" || true; git -c push.negotiate=true push -q origin v3 2>&1 | grep -v "^remote" | tail -2 || true
N=$(gh api repos/MithunSidhaarth/mithunsidhaarth.github.io/pulls -f title="$2" -f head=v3 -f base=main -f body="Update to MithunOS v3." --jq .number); sleep 4
gh api -X PUT repos/MithunSidhaarth/mithunsidhaarth.github.io/pulls/$N/merge -f merge_method=merge --jq '"merged \(.merged) \(.sha[0:7])"'
for i in $(seq 1 30); do sleep 8; r=$(gh api repos/MithunSidhaarth/mithunsidhaarth.github.io/commits/main/check-runs --jq '[.check_runs[]|.name+":"+(.conclusion // .status)]|join(" ")'); case "$r" in *deploy:success*|*failure*) break;; esac; done; echo "PR $N $r"

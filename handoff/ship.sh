# ship.sh VERSION "message": build, push v3, merge to main, wait for Pages
set -e
cd /home/claude/mithunsidhaarth.github.io; git checkout -q v3; git fetch -q --depth=20 origin main; git merge -q --no-edit origin/main 2>&1 | tail -1 || true
VER=$1 python3 /home/claude/build_site.py >/dev/null; git add -A; (git commit -q -m "$2" || true); git -c push.negotiate=true push -q origin v3 2>&1 | grep -v "^remote" | tail -2
N=$(gh api repos/MithunSidhaarth/mithunsidhaarth.github.io/pulls -f title="$2" -f head=v3 -f base=main -f body="Update to MithunOS v3." --jq .number); sleep 4
gh api -X PUT repos/MithunSidhaarth/mithunsidhaarth.github.io/pulls/$N/merge -f merge_method=merge --jq '"merged \(.merged) \(.sha[0:7])"'
for i in $(seq 1 30); do sleep 8; r=$(gh api repos/MithunSidhaarth/mithunsidhaarth.github.io/commits/main/check-runs --jq '[.check_runs[]|.name+":"+(.conclusion // .status)]|join(" ")'); case "$r" in *deploy:success*|*failure*) break;; esac; done; echo "PR $N $r"

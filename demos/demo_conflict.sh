set -euo pipefail

# Change to project root (one level above demos/)
cd "$(dirname "$0")/.."

# Require myvcs.py to be present
[ -f "myvcs.py" ] || { echo "ERROR: myvcs.py not found in $(pwd)"; exit 1; }

python3 myvcs.py init

echo "hello" > a.txt
python3 myvcs.py add a.txt
python3 myvcs.py commit -m "first commit"

python3 myvcs.py branch feature
python3 myvcs.py checkout feature

echo "feature line" >> a.txt
python3 myvcs.py add a.txt
python3 myvcs.py commit -m "add feature line"

python3 myvcs.py checkout main
echo "main change" >> a.txt
python3 myvcs.py add a.txt
python3 myvcs.py commit -m "main branch change"

python3 myvcs.py diff main feature || true
python3 myvcs.py merge feature || true

python3 myvcs.py log

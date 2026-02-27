set -e

# Change to project root (one level above demos/)
cd "$(dirname "$0")/.."

# Require myvcs.py to be present
[ -f "myvcs.py" ] || { echo "ERROR: myvcs.py not found in $(pwd)"; exit 1; }

python3 myvcs.py init

# First commit with two files
echo "base file a" > a.txt
echo "base file b" > b.txt
python3 myvcs.py add a.txt b.txt
python3 myvcs.py commit -m "base commit with a.txt and b.txt"

# Feature branch changes only b.txt
python3 myvcs.py branch feature
python3 myvcs.py checkout feature
echo "feature touches b" >> b.txt
python3 myvcs.py add b.txt
python3 myvcs.py commit -m "feature: update b.txt"

# Back on main, change only a.txt
python3 myvcs.py checkout main
echo "main touches a" >> a.txt
python3 myvcs.py add a.txt
python3 myvcs.py commit -m "main: update a.txt"

# Show diff for illustration
python3 myvcs.py diff main feature || true

# Merge feature into main – should be clean, no conflicts
python3 myvcs.py merge feature || true

# Show history
python3 myvcs.py log

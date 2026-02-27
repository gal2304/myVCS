set -e

# Change to project root (one level above demos/)
cd "$(dirname "$0")/.."

# Require myvcs.py to be present
[ -f "myvcs.py" ] || { echo "ERROR: myvcs.py not found in $(pwd)"; exit 1; }

python3 myvcs.py init

echo "quick test" > quick.txt
python3 myvcs.py add quick.txt
python3 myvcs.py commit -m "quick commit"

python3 myvcs.py log

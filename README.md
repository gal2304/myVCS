# MyVCS – A Learning-Oriented Version Control System in Python

## 📌 Overview

MyVCS is a lightweight **educational version control system** implemented in Python.  
It is **not designed to replace Git**, but rather to help computer science students (and anyone curious about internals of VCS tools) understand the **core concepts** behind version control: commits, branches, diffs, merges, and conflict resolution.

The project was built as part of a self-learning journey to deepen understanding of:
- How Git-like systems work under the hood.
- How data is stored, tracked, and managed in a repository.
- What happens behind commands like `init`, `add`, `commit`, `diff`, and `merge`.

This is **not a production tool** but a **learning project**, meant to be read, experimented with, and modified.

---

## 🛠️ Technologies & Tools

The implementation uses **pure Python 3** and the standard library only.  

### Key Python modules:
- **hashlib** – SHA-1 hashing for objects, mimicking Git's object model.  
- **zlib** – Compression and decompression of stored objects.  
- **os / pathlib / shutil** – Filesystem manipulation (creating `.myvcs/`, managing files).  
- **argparse** – Simple CLI (Command Line Interface).  
- **difflib** – Human-readable diffs between file versions.  
- **unittest / pytest** – For testing and validation.  

No external dependencies are required.

---

## 📂 Project Structure

```
myvcs_project/  
├─ myvcs.py              # Main CLI entry point  
├─ myvcs_lib/            # Core library with all logic  
│  ├─ __init__.py  
│  ├─ objects.py         # Object storage (blobs, trees, commits)  
│  ├─ index.py           # Staging area logic  
│  ├─ tree.py            # Snapshot (tree) construction  
│  ├─ commit.py          # Commit creation and reading  
│  ├─ refs.py            # Branches, HEAD, references  
│  ├─ diff.py            # Diffs between versions  
│  ├─ lca.py             # Lowest Common Ancestor (merges)  
│  ├─ merge.py           # Merge logic & conflicts  
│  └─ ignore.py          # Ignore patterns (.myvcsignore)  
├─ tests/                # Unit tests  
│  ├─ conftest.py  
│  ├─ test_objects.py  
│  ├─ test_index.py  
│  ├─ test_refs.py  
│  └─ test_diff_merge.py  
├─ demos/                # Demo scripts  
│  ├─ demo_conflict.sh   # Shows merge conflict  
│  ├─ demo_no_conflict.sh# Shows clean merge  
│  ├─ demo_quick.sh      # Minimal demo  
│  └─ cleanup.sh         # Cleanup utility  
└─ README.md             # Project documentation  
```

---

## ⚙️ Building Your Own

If you want to build a similar project for learning:

1. **Start simple**: implement `init`, `add`, and `commit` to learn how snapshots work.  
2. **Add branching**: track multiple lines of development using HEAD and refs.  
3. **Implement diff & merge**: add conflict markers and lowest common ancestor logic.  
4. **Refine step by step**: add logging, ignore files, tests, and CLI improvements.  

The goal is to gain intuition about version control internals by building them yourself.

---

## 🧪 Demos

Demos illustrate common workflows. Run them from the project root with:  
`bash demos/<script>.sh`

### Available Demo Scripts:
- **demo_conflict.sh** – Demonstrates a merge conflict (manual resolution required).  
- **demo_no_conflict.sh** – Clean merge example (branches edit different files).  
- **demo_quick.sh** – Minimal sanity test (init → add → commit → log).  
- **cleanup.sh** – Removes `.myvcs/` and temporary `.txt` files to reset environment.  

### Example Usage:
```bash
bash demos/demo_quick.sh
bash demos/cleanup.sh
```

---

## 🚀 Usage

### Basic Workflow:
```bash
python3 myvcs.py init
echo "hello" > hello.txt
python3 myvcs.py add hello.txt
python3 myvcs.py commit -m "initial commit"
python3 myvcs.py log
```

### Available Commands:
- `init` – Initialize a new repository
- `add` – Stage files for commit
- `commit` – Create a new commit
- `status` – Show repository status
- `log` – Display commit history
- `branch` – List or create branches
- `checkout` – Switch branches or commits
- `diff` – Show differences between versions
- `merge` – Merge branches

---

## 🎯 Why This Project Matters

This project is about learning by building:

- **Understanding commits, trees, and blobs.**
- **Practicing with branches and merges.**
- **Seeing conflict markers and resolving them.**

By exploring the code and demos, you build intuition that textbooks cannot provide.

### Ideas for Extension:
- Support remotes (push/pull).
- Improve staging index.
- Add colored diffs or visualization.
- Integrate editor-based merge resolution.

---

## 📜 License

This project is provided under the MIT License.  
Use it freely for learning and experimenting.
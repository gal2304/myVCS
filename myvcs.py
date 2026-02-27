#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# CLI entrypoint for myvcs.
# Provides commands: init, add, commit, status, log, branch, checkout, diff, merge.
# Each command delegates to myvcs_lib.* – this file stays thin and clear.


import argparse               # CLI with subcommands and flags
import sys                    # exit codes and stderr for errors
from pathlib import Path      # cross-platform path handling

# Internal modules – all real logic lives here
from myvcs_lib.objects import ensure_repo, init_repo
from myvcs_lib.index   import add_paths, show_status
from myvcs_lib.commit  import commit, print_log
from myvcs_lib.refs    import list_branches, create_branch, checkout_ref
from myvcs_lib.diff    import run_diff
from myvcs_lib.merge   import run_merge

def main() -> int:
    # main defines the CLI and routes to the appropriate commands.
    parser = argparse.ArgumentParser(
        prog="myvcs",
        description="A tiny Version Control System in Python"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)  # subcommand collection

    # init – create new repository
    sub.add_parser("init", help="initialize a .myvcs repository in the current directory")

    # add – stage files (hash blobs and put in store)
    ap_add = sub.add_parser("add", help="stage files (hash blobs and update index)")
    ap_add.add_argument("paths", nargs="+", help="files or directories to stage")

    # commit – save new snapshot with message
    ap_commit = sub.add_parser("commit", help="create a commit from the current index")
    ap_commit.add_argument("-m", "--message", required=True, help="commit message")
    ap_commit.add_argument("--author", default="You <you@example.com>", help="author identity")

    # status – show status
    sub.add_parser("status", help="show staged files and modifications since add")

    # log – show history
    sub.add_parser("log", help="print commit history from current HEAD")

    # branch – create/list branches
    ap_branch = sub.add_parser("branch", help="list or create branches")
    ap_branch.add_argument("name", nargs="?", help="new branch name (omit to list)")

    # checkout – switch to branch/commit
    ap_checkout = sub.add_parser("checkout", help="switch to a branch or commit and update working tree")
    ap_checkout.add_argument("ref", help="branch name or commit OID")

    # diff – show differences
    ap_diff = sub.add_parser("diff", help="show unified diff between refs or working/index")
    ap_diff.add_argument("ref1", nargs="?", help="left side ref (omit to compare working vs index)")
    ap_diff.add_argument("ref2", nargs="?", help="right side ref")

    # merge – 3-way merge
    ap_merge = sub.add_parser("merge", help="merge another ref into the current branch")
    ap_merge.add_argument("ref", help="the ref to merge into the current branch")

    args = parser.parse_args()  # parse CLI arguments

    try:
        if args.cmd == "init":
            init_repo()          # create .myvcs/
            return 0             # success

        ensure_repo()            # other commands require being inside a repo

        if args.cmd == "add":
            add_paths([Path(p) for p in args.paths])  # add all paths to index
            return 0

        if args.cmd == "commit":
            commit(args.message, args.author)         # create commit
            return 0

        if args.cmd == "status":
            show_status()                              # print status
            return 0

        if args.cmd == "log":
            print_log()                                # print history
            return 0

        if args.cmd == "branch":
            if args.name:
                create_branch(args.name)               # create new branch
            else:
                list_branches()                        # list branches
            return 0

        if args.cmd == "checkout":
            return 0 if checkout_ref(args.ref) else 1  # switch to branch/commit (1 if refused)

        if args.cmd == "diff":
            run_diff(args.ref1, args.ref2)             # run diff
            return 0

        if args.cmd == "merge":
            ok = run_merge(args.ref)                   # merge
            return 0 if ok else 1                      # 1 if conflicts to resolve manually

        parser.print_help()                            # should not reach here
        return 2
    except Exception as e:
        print(f"myvcs: error: {e}", file=sys.stderr)   # user-friendly error message
        return 2

if __name__ == "__main__":
    raise SystemExit(main())                           # run main and return exit code

#!/usr/bin/env python3
"""Where a pair review keeps its state, and the commits that arrived since the last check.

  pair-review.py check [--repo DIR]

Prints the path of the state file, the head, and every commit that reached the branch or its
remote since the last check, with the files each one touches; a merge is one line, the commits
it brings in are not listed. The state file is in the git
directory all worktrees share, `pair-review/<branch>.md`, so any checkout of the branch finds
it. The heads are recorded beside it in `<branch>.head`, so a commit is reported once.

Exit codes: 0 printed, 2 not a branch or git failed.
"""
import argparse
import os
import re
import subprocess
import sys


def die(msg):
    print("pair-review: " + msg, file=sys.stderr)
    sys.exit(2)


def git(repo, *args, ok=False):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if r.returncode:
        if ok:
            return None
        die("git %s: %s" % (" ".join(args), r.stderr.strip()))
    return r.stdout.strip()


def check(repo):
    branch = git(repo, "symbolic-ref", "--short", "-q", "HEAD", ok=True)
    if not branch:
        die("HEAD is detached: check out the branch under review")
    common = os.path.abspath(os.path.join(repo, git(repo, "rev-parse", "--git-common-dir")))
    folder = os.path.join(common, "pair-review")
    os.makedirs(folder, exist_ok=True)
    stem = os.path.join(folder, re.sub(r"[^A-Za-z0-9._-]+", "-", branch))
    state, seen_file = stem + ".md", stem + ".head"

    remote = git(repo, "config", "branch.%s.remote" % branch, ok=True)
    if remote and git(repo, "fetch", "-q", remote, ok=True) is None:
        print("fetch failed: the remote was not read")
    head = git(repo, "rev-parse", "HEAD")
    tips = [head]
    upstream = git(repo, "rev-parse", "-q", "--verify", "@{u}", ok=True)
    if upstream and upstream != head:
        tips.append(upstream)

    print("state: %s (%s)" % (state, "exists" if os.path.exists(state) else "not written yet"))
    print("head: " + head[:7])
    seen = open(seen_file).read().split() if os.path.exists(seen_file) else []
    known = [s for s in seen if git(repo, "cat-file", "-e", s + "^{commit}", ok=True) is not None]
    if not seen:
        print("first check: nothing to compare with")
    else:
        if len(known) < len(seen):
            print("a commit seen before is gone from this repository: the history was rewritten")
        new = git(repo, "rev-list", "--reverse", "--first-parent", *tips, *["^" + s for s in known]).split() if known else []
        if not known:
            print("new commits: not listed, there is no seen commit left to compare with")
        elif not new:
            print("new commits: none")
        for sha in new:
            subject = git(repo, "show", "-s", "--format=%h  %an  %s", sha)
            parents = git(repo, "show", "-s", "--format=%p", sha).split()
            files = git(repo, "diff", "--name-only", sha + "^1", sha, ok=True)
            files = files.splitlines() if files else []
            away = git(repo, "merge-base", "--is-ancestor", sha, head, ok=True) is None
            merge = "  (a merge, files touched: %d)" % len(files) if len(parents) > 1 else ""
            print("new commit: %s%s%s" % (subject, merge, "  (on the remote only: pull it)" if away else ""))
            if len(parents) < 2:
                for f in files:
                    print("    " + f)
    with open(seen_file, "w") as f:
        f.write("\n".join(tips) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("cmd", choices=["check"])
    p.add_argument("--repo", default=".")
    a = p.parse_args()
    check(a.repo)


if __name__ == "__main__":
    main()

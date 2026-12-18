#!/usr/bin/env python3
"""Strip packages unreachable from AngelaMihomo's embedded tsnet usage.

Reachable set = go list -deps (incl. test imports of retained packages)
for tsnet + adapter-imported packages, across linux/windows/darwin/android.
Everything else under the module is deleted, then `go mod tidy` prunes go.mod.
Re-run after each upstream rebase; see ANGELA.md.
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRY = [
    "tailscale.com", "tailscale.com/tsnet", "tailscale.com/envknob",
    "tailscale.com/hostinfo", "tailscale.com/ipn", "tailscale.com/ipn/ipnstate",
    "tailscale.com/net/netmon", "tailscale.com/net/tsaddr",
    "tailscale.com/tailcfg", "tailscale.com/types/key", "tailscale.com/types/views",
]
KEEP_TOP = {"LICENSE", "PATENTS", "VERSION.txt", "README.md", "ANGELA.md",
            "go.mod", "go.sum", "header.txt", "tools",
            "go.toolchain.rev", "go.toolchain.next.rev"}

def reachable():
    pkgs = set()
    for goos in ("linux", "windows", "darwin", "android"):
        env = dict(os.environ, GOOS=goos, GOARCH="arm64", CGO_ENABLED="0")
        out = subprocess.run(
            ["go", "list", "-deps", "-test", "-f", "{{.ImportPath}}"] + ENTRY,
            cwd=ROOT, env=env, capture_output=True, text=True)
        if out.returncode:
            sys.exit(f"go list {goos} failed:\n{out.stderr[-2000:]}")
        pkgs.update(p for p in out.stdout.splitlines()
                    if p.startswith("tailscale.com"))
    return pkgs

def main():
    pkgs = reachable()
    dirs = set()
    for p in pkgs:
        d = p[len("tailscale.com"):].strip("/")
        dirs.add(d or ".")
    removed = 0
    for base, sub, files in os.walk(ROOT, topdown=False):
        rel = os.path.relpath(base, ROOT)
        if rel.startswith(".git"):
            continue
        if rel == ".":
            for f in files:
                if f not in KEEP_TOP and not f.endswith(".go"):
                    os.remove(os.path.join(base, f)); removed += 1
            continue
        if rel.split(os.sep)[0] in KEEP_TOP:
            continue
        if rel not in dirs:
            for f in files:
                os.remove(os.path.join(base, f)); removed += 1
    for base, sub, files in os.walk(ROOT, topdown=False):
        if ".git" in base:
            continue
        if not os.listdir(base) and base != ROOT:
            os.rmdir(base)
    print(f"retained {len(dirs)} package dirs, removed {removed} files")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Strip packages unreachable from AngelaMihomo's embedded tsnet usage.

Reachable set = closure of go list -deps for tsnet + adapter-imported
packages across all shipped GOOS/GOARCH combos, plus test imports of
whitelisted packages. Everything else is deleted, non-whitelisted
_test.go files are dropped, then `go mod tidy` prunes go.mod.
Re-run after each upstream rebase; see ANGELA.md.
"""
import os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRY = [
    "tailscale.com", "tailscale.com/tsnet", "tailscale.com/envknob",
    "tailscale.com/hostinfo", "tailscale.com/ipn", "tailscale.com/ipn/ipnstate",
    "tailscale.com/net/netmon", "tailscale.com/net/tsaddr",
    "tailscale.com/tailcfg", "tailscale.com/types/key", "tailscale.com/types/views",
]
KEEP_TOP = {"LICENSE", "PATENTS", "VERSION.txt", "README.md", "ANGELA.md",
            "go.mod", "go.sum", "header.txt", "tools", "ALPINE.txt",
            "go.toolchain.rev", "go.toolchain.next.rev"}
TEST_KEEP = {"net/tsdial", "net/dnscache", "net/dnsfallback",
             "feature/oauthkey", "net/netmon", "net/dns/resolver"}
PLATFORMS = [("linux", "amd64"), ("linux", "arm64"), ("windows", "amd64"),
             ("darwin", "arm64"), ("darwin", "amd64"), ("android", "arm64"),
             ("android", "arm"), ("android", "amd64"), ("js", "wasm")]

ENABLE_TAGS = ",".join("ts_enable_" + t for t in (
    "clientmetrics dbus debug debugeventbus logtail networkmanager "
    "resolved syspolicy useproxy usermetrics webclient").split())

def go_list(goos, goarch, test, pkgs, tags=""):
    env = dict(os.environ, GOOS=goos, GOARCH=goarch, CGO_ENABLED="0")
    args = ["go", "list", "-e", "-deps", "-f", "{{.ImportPath}}"]
    if test:
        args.insert(4, "-test")
    if tags:
        args += ["-tags", tags]
    out = subprocess.run(args + sorted(pkgs), cwd=ROOT, env=env,
                         capture_output=True, text=True)
    return {p for p in out.stdout.splitlines() if p.startswith("tailscale.com")}

def reachable():
    pkgs = set(ENTRY)
    pkgs |= go_list("linux", "amd64", True,
                    {"tailscale.com/" + d for d in TEST_KEEP})
    # Closure: a retained package's platform-specific files may import
    # packages the entry set does not reach on that platform.
    while True:
        grown = set(pkgs)
        for goos, goarch in PLATFORMS:
            grown |= go_list(goos, goarch, False, pkgs)
        for goos, goarch in (("linux", "amd64"), ("windows", "amd64")):
            grown |= go_list(goos, goarch, False, pkgs, ENABLE_TAGS)
        if grown == pkgs:
            return pkgs
        pkgs = grown

def main():
    pkgs = reachable()
    dirs = {(p[len("tailscale.com"):].strip("/") or ".") for p in pkgs}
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
        elif rel not in TEST_KEEP:
            for f in files:
                if f.endswith("_test.go"):
                    os.remove(os.path.join(base, f)); removed += 1
    for base, sub, files in os.walk(ROOT, topdown=False):
        if ".git" in base:
            continue
        if not os.listdir(base) and base != ROOT:
            os.rmdir(base)
    print(f"retained {len(dirs)} package dirs, removed {removed} files")

if __name__ == "__main__":
    main()

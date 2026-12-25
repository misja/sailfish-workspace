#!/usr/bin/python3
"""Scoped SDK 3.14.2 workaround: omit image device nodes in unprivileged LXD."""
import hashlib
import os
from pathlib import Path
import sys
import tarfile

EXPECTED = "e33024aacb001936dd6eec22bec94f1da3e57e0f4935254013dae38da3722ae0"
CONTEXT = Path("/home/ubuntu/SailfishOS/mersdk")

def adapt(context):
    source = context / "sailfish.tar.xz"
    if hashlib.file_digest(source.open("rb"), "sha256").hexdigest() != EXPECTED:
        raise RuntimeError("SDK engine archive changed; review required")
    target = context / "sailfish-lxd.tar.gz"
    omitted = []
    with tarfile.open(source, "r|xz") as src, tarfile.open(target, "w|gz", compresslevel=1) as dst:
        for member in src:
            if member.ischr() or member.isblk():
                omitted.append(member.name)
                continue
            dst.addfile(member, src.extractfile(member) if member.isfile() else None)
    dockerfile = context / "Dockerfile"
    original = dockerfile.read_text()
    if "ADD sailfish.tar.xz /" not in original:
        raise RuntimeError("Unexpected SDK Dockerfile; review required")
    (context / "Dockerfile.upstream").write_text(original)
    dockerfile.write_text(original.replace("ADD sailfish.tar.xz /", "ADD sailfish-lxd.tar.gz /", 1))
    print("LXD SDK adaptation: omitted device nodes: " + ", ".join(omitted), flush=True)

if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "build" and Path(args[-1]).resolve() == CONTEXT:
        adapt(CONTEXT)
    if args and args[0] == "run" and "sailfish-sdk-build-engine:ubuntu" in args:
        marker = "tar -C /srv/mer --numeric-owner -xpf /host_install/mersdk/sailfish-tools.tar.xz"
        if marker in args[-1]:
            tooling = CONTEXT / "sailfish-tools.tar.xz"
            expected = "dd7ed0cfaad4287af3475e5b8f3ae6251bc6e41beb99e769174e9d245342ff74"
            if hashlib.file_digest(tooling.open("rb"), "sha256").hexdigest() != expected:
                raise RuntimeError("SDK tooling archive changed; review required")
            exclusions = " ".join("--exclude='*/dev/" + name + "'" for name in
                                  ("null", "urandom", "random", "full", "ptmx", "tty", "zero"))
            args[-1] = args[-1].replace(marker, "tar " + exclusions + marker[3:], 1)
            print("LXD SDK adaptation: omit tooling target device nodes", flush=True)
    os.execv("/usr/bin/docker", ["/usr/bin/docker", *args])

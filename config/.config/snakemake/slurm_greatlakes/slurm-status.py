#!/usr/bin/env python3
"""Snakemake cluster-status script with a shared sacct cache.

Snakemake 7 calls this once per active job. Great Lakes site policy allows at most one
scheduler query (sacct/squeue/scontrol) per minute, so instead of one sacct call per job this
script refreshes a single cached `sacct` listing of all the user's recent jobs at most every
CACHE_TTL seconds (under a file lock) and answers each job from that cache. A job submitted
after the last refresh is not in the cache yet and is reported as running.
"""
import fcntl
import os
import subprocess as sp
import sys
import time

CACHE_TTL = 60
CACHE = os.path.expanduser(f"~/.cache/snakemake_slurm_status.{os.environ.get('USER', 'user')}.tsv")

FAILED = {"BOOT_FAIL", "OUT_OF_MEMORY", "DEADLINE", "FAILED", "NODE_FAIL", "PREEMPTED", "TIMEOUT",
          "SUSPENDED"}  # SUSPENDED: unclear whether running or failed; treated as failed as before


def refresh_if_stale():
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try:
            fresh = time.time() - os.path.getmtime(CACHE) < CACHE_TTL
        except FileNotFoundError:
            fresh = False
        if not fresh:
            out = sp.run(["sacct", "-P", "-n", "-X", "-u", os.environ["USER"], "-S", "now-3days",
                          "--format=JobIDRaw,State"], capture_output=True, text=True)
            if out.returncode == 0:
                tmp = f"{CACHE}.{os.getpid()}"
                with open(tmp, "w") as f:
                    f.write(out.stdout)
                os.replace(tmp, CACHE)
            else:
                # keep the old cache; touch nothing so the next call retries after the TTL anyway
                os.utime(CACHE, None) if os.path.exists(CACHE) else None


def main(jobid):
    refresh_if_stale()
    states = {}
    try:
        with open(CACHE) as f:
            for line in f:
                p = line.rstrip("\n").split("|")
                if len(p) >= 2:
                    states[p[0]] = p[1]
    except FileNotFoundError:
        pass
    status = states.get(jobid)
    if status is None:
        print("running")
    elif status == "COMPLETED":
        print("success")
    elif status in FAILED or status.startswith("CANCELLED"):
        print("failed")
    else:
        print("running")


if __name__ == "__main__":
    main(sys.argv[1])

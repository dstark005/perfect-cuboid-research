"""memguard.py -- hard memory ceiling + peak-RSS reporting for research jobs.

WHY THIS EXISTS (2026-08-28): a WSL OOM killed every running job. Two unbounded
allocations were live at once -- `lvalue_lane.py` sets PARI `parisizemax` to 8 GB and six
lanes were running on a 48 GB box, while the Sage QC pilot had an unbounded
`E.point_search(...)` fallback. Neither had a ceiling, so the kernel, not the program,
decided what died. Every long job in this project must now cap itself and report its peak.

Use:
    from memguard import cap_memory, peak_rss_gb, watch
    cap_memory(6)                 # process dies with MemoryError at 6 GB, not the machine
    ...
    print(peak_rss_gb())          # high-water mark for this process
"""
import resource, os, sys, threading, time

def cap_memory(gb):
    """Hard-cap this process's address space. Exceeding it raises MemoryError in Python
    (or a clean allocation failure in a C extension) instead of triggering a system OOM."""
    nbytes = int(gb * (1 << 30))
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    new_hard = hard if hard != resource.RLIM_INFINITY and hard < nbytes else nbytes
    resource.setrlimit(resource.RLIMIT_AS, (nbytes, new_hard))
    return gb

def peak_rss_gb():
    """Peak RSS of this process in GB (ru_maxrss is KB on Linux)."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0)

def current_rss_gb(pid=None):
    try:
        with open(f"/proc/{pid or os.getpid()}/statm") as fh:
            return int(fh.read().split()[1]) * os.sysconf("SC_PAGE_SIZE") / (1 << 30)
    except Exception:
        return float("nan")

def watch(label, interval=15, limit_gb=None, stream=sys.stderr):
    """Background sampler: logs RSS every `interval`s; if `limit_gb` is passed and exceeded,
    logs loudly (the RLIMIT is what actually stops it). Daemon thread, never blocks exit."""
    def _loop():
        hi = 0.0
        while True:
            r = current_rss_gb()
            if r > hi:
                hi = r
                if hi > 1.0:
                    print(f"[mem] {label} RSS {r:.2f} GB (peak)", file=stream, flush=True)
            if limit_gb and r > limit_gb:
                print(f"[mem] {label} EXCEEDED {limit_gb} GB", file=stream, flush=True)
            time.sleep(interval)
    t = threading.Thread(target=_loop, daemon=True); t.start(); return t

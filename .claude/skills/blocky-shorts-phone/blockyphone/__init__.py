"""blocky-shorts-phone package."""
import os


def usable_cpus():
    """CPUs this process may really use (a container or an affinity limit can be lower than the machine's count)."""
    try:
        return len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        pass
    f = getattr(os, 'process_cpu_count', None)
    return (f() if f else None) or os.cpu_count() or 1

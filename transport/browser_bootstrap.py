"""Inside the private browser namespace: bind inherited CDP pipes and exec."""
import os
import resource

# Runs only after systemd and bubblewrap established the browser containment.
# Chromium reserves substantial virtual address space; physical memory stays
# bounded by the whole-scope cgroup. The PBLang worker keeps its hard AS limit.
if resource.getrlimit(resource.RLIMIT_AS)[1] != resource.RLIM_INFINITY:
    raise ValueError("browser hard address-space limit unsupported")
resource.setrlimit(resource.RLIMIT_AS, (resource.RLIM_INFINITY, resource.RLIM_INFINITY))
os.dup2(0, 3)
os.dup2(1, 4)
null = os.open("/dev/null", os.O_RDWR)
os.dup2(null, 0)
os.dup2(null, 1)
os.execv("/app/chrome-headless-shell", ["/app/chrome-headless-shell", "--remote-debugging-pipe",
    "--disable-gpu", "--no-first-run", "--user-data-dir=/tmp/profile"])

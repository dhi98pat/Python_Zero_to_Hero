#!/usr/bin/env python3
"""
devops_health_monitor.py
------------------------
Real-world DevOps automation: server health check + self-healing.

What it does
  1. Checks disk usage and memory usage against thresholds
  2. Checks that required TCP ports are reachable (SSH, HTTP, DB ...)
  3. Checks that systemd services are running, restarts them if not
  4. Cleans up log files older than N days
  5. Writes a JSON report (can be fed to Slack / Grafana / cron mail)

Usage
  python3 devops_health_monitor.py                # dry run (safe, default)
  python3 devops_health_monitor.py --apply        # really restart/delete
  python3 devops_health_monitor.py --apply --log-dir /var/log/myapp

Cron example (every 5 minutes)
  */5 * * * * /usr/bin/python3 /opt/scripts/devops_health_monitor.py --apply

Python concepts shown (variables + keywords are marked in comments)
  Variables : str, int, float, bool, None, list, tuple, set, dict
  Keywords  : import, from, as, def, class, return, if/elif/else, for, while,
              break, continue, try/except/else/finally, raise, with, in, not,
              and, or, is, lambda, global, pass, assert, yield, del, True/False/None
"""

# ---------------------------------------------------------------- imports ----
import argparse                      # keyword: import
import json
import logging
import os
import shutil
import socket
import subprocess
import time
from datetime import datetime        # keywords: from ... import
from pathlib import Path as P        # keyword: as  (alias)

# ------------------------------------------------------ configuration (vars) --
# Constants (UPPER_CASE is the convention for values that never change)
APP_NAME = "prod-web-01"                      # str
DISK_THRESHOLD_PERCENT = 80                   # int
MEMORY_THRESHOLD_PERCENT = 85.0               # float
LOG_RETENTION_DAYS = 7                        # int
CONNECT_TIMEOUT_SECONDS = 2                   # int
MAX_RESTART_RETRIES = 3                       # int
DRY_RUN = True                                # bool  (changed by --apply)
SLACK_WEBHOOK = None                          # NoneType (not configured)

CRITICAL_SERVICES = ["nginx", "docker", "ssh"]          # list  (ordered, mutable)
REQUIRED_PORTS = {                                       # dict  (key -> value)
    "ssh": 22,
    "http": 80,
    "https": 443,
}
LOG_EXTENSIONS = (".log", ".gz", ".old")                 # tuple (immutable)
IGNORED_FILES = {"keep.log", "audit.log"}                # set   (unique items)

# Global mutable state to demonstrate the `global` keyword
issues_found = 0

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(APP_NAME)


# ------------------------------------------------------------ helper funcs ----
def record_issue(message):
    """Count + log a problem. Uses the `global` keyword."""
    global issues_found                       # keyword: global
    issues_found += 1
    log.warning(message)


def run_cmd(command, timeout=10):
    """Run a shell command safely and return (exit_code, output)."""
    try:                                      # keyword: try
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return result.returncode, (result.stdout + result.stderr).strip()
    except FileNotFoundError:                 # keyword: except
        return 127, f"command not found: {command[0]}"
    except subprocess.TimeoutExpired:
        return 124, "command timed out"


# ------------------------------------------------------------------ checks ----
def check_disk(path="/"):
    """Return disk usage info for a mount point."""
    total, used, free = shutil.disk_usage(path)           # tuple unpacking
    percent = round(used / total * 100, 1)                # float
    status = "OK"                                         # str

    if percent >= DISK_THRESHOLD_PERCENT:                 # if
        status = "CRITICAL"
        record_issue(f"Disk {path} at {percent}% (limit {DISK_THRESHOLD_PERCENT}%)")
    elif percent >= DISK_THRESHOLD_PERCENT - 10:          # elif
        status = "WARNING"
    else:                                                 # else
        status = "OK"

    return {"path": path, "used_percent": percent,
            "free_gb": round(free / 1024 ** 3, 2), "status": status}


def check_memory():
    """Read /proc/meminfo (Linux). Returns None when not available."""
    meminfo_path = P("/proc/meminfo")
    if not meminfo_path.exists():                         # keyword: not
        return None                                       # keyword: None

    values = {}
    with open(meminfo_path) as handle:                    # keyword: with
        for line in handle:                               # keyword: for
            key, _, rest = line.partition(":")
            values[key] = int(rest.strip().split()[0])    # kB

    total = values.get("MemTotal", 1)
    available = values.get("MemAvailable", 0)
    used_percent = round((total - available) / total * 100, 1)

    status = "CRITICAL" if used_percent >= MEMORY_THRESHOLD_PERCENT else "OK"
    if status == "CRITICAL":
        record_issue(f"Memory at {used_percent}% (limit {MEMORY_THRESHOLD_PERCENT}%)")
    return {"used_percent": used_percent, "status": status}


def check_port(host, port):
    """True if a TCP connection succeeds."""
    try:
        with socket.create_connection((host, port), timeout=CONNECT_TIMEOUT_SECONDS):
            return True                                   # keyword: True
    except (OSError, socket.timeout):
        return False                                      # keyword: False


def check_ports(host="127.0.0.1"):
    results = {}
    for name, port in REQUIRED_PORTS.items():
        is_open = check_port(host, port)
        results[name] = {"port": port, "open": is_open}
        if not is_open:
            record_issue(f"Port {port} ({name}) is closed on {host}")
    return results


# --------------------------------------------------------- service healing ----
def service_is_active(service):
    code, output = run_cmd(["systemctl", "is-active", service])
    return code == 0 and output == "active"               # keyword: and


def restart_service(service):
    """Try to restart a service up to MAX_RESTART_RETRIES times."""
    attempt = 0
    while attempt < MAX_RESTART_RETRIES:                  # keyword: while
        attempt += 1
        if DRY_RUN:
            log.info("[DRY-RUN] would restart %s (attempt %d)", service, attempt)
            return "dry-run"

        code, output = run_cmd(["systemctl", "restart", service], timeout=30)
        time.sleep(2)

        if code == 0 and service_is_active(service):
            log.info("Service %s restarted on attempt %d", service, attempt)
            return "restarted"
        if attempt == MAX_RESTART_RETRIES:                # last attempt failed
            break                                         # keyword: break
        log.warning("Restart failed (%s). Retrying...", output)
    else:                                                 # while-else: no break
        pass                                              # keyword: pass

    return "failed"


def check_services():
    report = {}
    # shutil.which tells us if systemctl exists (it won't in Docker/macOS)
    if shutil.which("systemctl") is None:                 # keyword: is
        log.info("systemctl not found - skipping service checks")
        return {"skipped": "systemctl not available"}

    for service in CRITICAL_SERVICES:
        if service_is_active(service):
            report[service] = "active"
            continue                                      # keyword: continue

        record_issue(f"Service {service} is NOT running")
        report[service] = restart_service(service)
    return report


# -------------------------------------------------------------- log cleanup ----
def iter_old_logs(directory, days):
    """Generator: yields old log files one by one (keyword: yield)."""
    cutoff = time.time() - days * 86400
    for file in P(directory).rglob("*"):
        if (file.is_file()
                and file.suffix in LOG_EXTENSIONS
                and file.name not in IGNORED_FILES
                and file.stat().st_mtime < cutoff):
            yield file


def cleanup_logs(directory, days=LOG_RETENTION_DAYS):
    directory = P(directory)
    if not directory.is_dir():
        return {"deleted": 0, "freed_mb": 0.0, "note": "directory not found"}

    deleted, freed_bytes = 0, 0                           # multiple assignment
    for old_file in iter_old_logs(directory, days):
        size = old_file.stat().st_size
        if DRY_RUN:
            log.info("[DRY-RUN] would delete %s (%d bytes)", old_file, size)
        else:
            try:
                old_file.unlink()
            except PermissionError as error:              # `as` binds the exception
                log.error("Cannot delete %s: %s", old_file, error)
                continue
        deleted += 1
        freed_bytes += size

    return {"deleted": deleted, "freed_mb": round(freed_bytes / 1024 ** 2, 2)}


# --------------------------------------------------------------- reporting ----
class HealthReport:
    """Collects every check result and saves it as JSON."""

    def __init__(self, hostname):                         # keyword: class / def
        self.hostname = hostname
        self.started = datetime.now()
        self.sections = {}

    def add(self, name, data):
        self.sections[name] = data

    def severity(self):
        """Compute overall status using a lambda + any()."""
        is_bad = lambda value: "CRITICAL" in json.dumps(value)   # keyword: lambda
        if any(is_bad(v) for v in self.sections.values()):
            return "CRITICAL"
        return "DEGRADED" if issues_found > 0 else "HEALTHY"

    def save(self, output_file):
        payload = {
            "host": self.hostname,
            "timestamp": self.started.isoformat(timespec="seconds"),
            "dry_run": DRY_RUN,
            "overall": self.severity(),
            "issues": issues_found,
            "checks": self.sections,
        }
        with open(output_file, "w") as handle:
            json.dump(payload, handle, indent=2)
        return payload


def notify_slack(summary):
    """Placeholder: post to Slack only if a webhook is configured."""
    if SLACK_WEBHOOK is None:
        return
    raise NotImplementedError("Add `requests.post(SLACK_WEBHOOK, json=...)` here")  # keyword: raise


# -------------------------------------------------------------------- main ----
def parse_args():
    parser = argparse.ArgumentParser(description="DevOps health monitor")
    parser.add_argument("--apply", action="store_true",
                        help="actually restart services / delete logs")
    parser.add_argument("--log-dir", default="/tmp/demo_logs",
                        help="directory to clean old logs from")
    parser.add_argument("--report", default="health_report.json")
    return parser.parse_args()


def main():
    global DRY_RUN
    args = parse_args()
    DRY_RUN = not args.apply

    log.info("Starting health check on %s (dry_run=%s)", APP_NAME, DRY_RUN)
    report = HealthReport(socket.gethostname())

    report.add("disk", check_disk("/"))
    report.add("memory", check_memory())
    report.add("ports", check_ports())
    report.add("services", check_services())
    report.add("log_cleanup", cleanup_logs(args.log_dir))

    try:
        payload = report.save(args.report)
    except OSError as error:
        log.error("Could not write report: %s", error)
        raise SystemExit(2)                               # non-zero exit for cron/CI
    else:                                                 # runs only if no exception
        log.info("Report saved to %s", args.report)
    finally:                                              # always runs
        log.info("Health check finished in %.2fs",
                 (datetime.now() - report.started).total_seconds())

    assert payload["overall"] in ("HEALTHY", "DEGRADED", "CRITICAL")  # keyword: assert
    notify_slack(payload) if SLACK_WEBHOOK else None

    # Exit code lets Jenkins / GitHub Actions / cron detect failure
    raise SystemExit(0 if payload["overall"] == "HEALTHY" else 1)


if __name__ == "__main__":
    main()
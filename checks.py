"""
checks.py - Analyze collected system data and flag potential issues
"""

from dataclasses import dataclass


@dataclass
class HealthFlag:
    severity: str    # "WARNING" or "INFO"
    category: str
    message: str
    recommendation: str


# Thresholds
CPU_WARNING      = 85.0   # % usage
RAM_WARNING      = 85.0   # % usage
DISK_WARNING     = 85.0   # % usage
DISK_CRITICAL    = 95.0   # % usage
SWAP_WARNING     = 50.0   # % usage


def run_checks(report: dict) -> list[HealthFlag]:
    """Run all health checks against a collected report. Returns a list of flags."""
    flags = []

    # CPU check
    cpu_usage = report["cpu"]["usage_percent"]
    if cpu_usage >= CPU_WARNING:
        flags.append(HealthFlag(
            severity="WARNING",
            category="CPU",
            message=f"CPU usage is high: {cpu_usage}%",
            recommendation="Check top processes for runaway tasks. Consider closing unused applications.",
        ))

    # RAM check
    ram_pct = report["memory"]["ram_percent"]
    if ram_pct >= RAM_WARNING:
        flags.append(HealthFlag(
            severity="WARNING",
            category="Memory",
            message=f"RAM usage is high: {ram_pct}%",
            recommendation="Review running processes. Consider adding more RAM or closing memory-heavy apps.",
        ))

    # Swap check
    swap_pct = report["memory"]["swap_percent"]
    if swap_pct >= SWAP_WARNING:
        flags.append(HealthFlag(
            severity="WARNING",
            category="Memory",
            message=f"Swap usage is elevated: {swap_pct}%",
            recommendation="High swap usage often means RAM is nearly exhausted. Investigate memory usage.",
        ))

    # Disk checks
    for disk in report["disks"]:
        if disk["percent"] >= DISK_CRITICAL:
            flags.append(HealthFlag(
                severity="WARNING",
                category="Disk",
                message=f"Disk {disk['mountpoint']} is critically full: {disk['percent']}% used ({disk['free_gb']} GB free)",
                recommendation="Free up space immediately. Delete temp files, old logs, or move data to external storage.",
            ))
        elif disk["percent"] >= DISK_WARNING:
            flags.append(HealthFlag(
                severity="WARNING",
                category="Disk",
                message=f"Disk {disk['mountpoint']} is getting full: {disk['percent']}% used ({disk['free_gb']} GB free)",
                recommendation="Consider cleaning up files or archiving old data.",
            ))

    # Network — flag interfaces that are down
    for iface in report["network"]:
        if not iface["is_up"] and iface["ipv4"] != "N/A":
            flags.append(HealthFlag(
                severity="INFO",
                category="Network",
                message=f"Interface '{iface['name']}' has an IP assigned but is currently down.",
                recommendation="Check cable connections or network adapter settings.",
            ))

    return flags


def overall_status(flags: list[HealthFlag]) -> str:
    """Return an overall health status string based on flags."""
    if any(f.severity == "WARNING" for f in flags):
        return "NEEDS ATTENTION"
    if any(f.severity == "INFO" for f in flags):
        return "HEALTHY (with notes)"
    return "HEALTHY"

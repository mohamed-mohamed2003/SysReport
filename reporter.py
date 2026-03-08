"""
reporter.py - Format and output system reports
"""

import json
import os
from datetime import datetime
from checks import HealthFlag

# ANSI colors
RED    = "\033[91m"
YELLOW = "\033[93m"
GREEN  = "\033[92m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"


def _bar(percent, width=30):
    """Generate a simple ASCII progress bar."""
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    color = GREEN if percent < 70 else YELLOW if percent < 90 else RED
    return f"{color}{bar}{RESET} {percent}%"


def _flag_color(severity):
    return RED if severity == "WARNING" else CYAN


def print_report(report: dict, flags: list[HealthFlag], status: str) -> None:
    """Print a formatted system report to the terminal."""
    divider = "─" * 58
    s = report["system"]
    cpu = report["cpu"]
    mem = report["memory"]

    # Header
    status_color = GREEN if status == "HEALTHY" else YELLOW if "notes" in status else RED
    print(f"\n{BOLD}{divider}{RESET}")
    print(f"{BOLD}  SysReport — System Information & Health Check{RESET}")
    print(f"{divider}")
    print(f"  Generated : {report['generated_at']}")
    print(f"  Status    : {status_color}{BOLD}{status}{RESET}")
    print(f"{divider}\n")

    # System
    print(f"{BOLD}  [ SYSTEM ]{RESET}")
    print(f"  Hostname      : {s['hostname']}")
    print(f"  OS            : {s['os']}")
    print(f"  Architecture  : {s['architecture']}")
    print(f"  Processor     : {s['processor']}")
    print(f"  Boot Time     : {s['boot_time']}")
    print(f"  Uptime        : {s['uptime']}")

    # CPU
    print(f"\n{BOLD}  [ CPU ]{RESET}")
    print(f"  Physical Cores : {cpu['physical_cores']}")
    print(f"  Logical Cores  : {cpu['logical_cores']}")
    print(f"  Frequency      : {cpu['freq_current_mhz']} MHz (max {cpu['freq_max_mhz']} MHz)")
    print(f"  Usage          : {_bar(cpu['usage_percent'])}")

    # Memory
    print(f"\n{BOLD}  [ MEMORY ]{RESET}")
    print(f"  RAM   : {_bar(mem['ram_percent'])}  ({mem['ram_used_gb']} / {mem['ram_total_gb']} GB)")
    print(f"  Swap  : {_bar(mem['swap_percent'])}  ({mem['swap_used_gb']} / {mem['swap_total_gb']} GB)")

    # Disks
    print(f"\n{BOLD}  [ DISK ]{RESET}")
    for disk in report["disks"]:
        print(f"  {disk['mountpoint']} ({disk['fstype']})")
        print(f"    {_bar(disk['percent'])}  ({disk['used_gb']} / {disk['total_gb']} GB used, {disk['free_gb']} GB free)")

    # Network
    print(f"\n{BOLD}  [ NETWORK ]{RESET}")
    for iface in report["network"]:
        status_indicator = f"{GREEN}UP{RESET}" if iface["is_up"] else f"{RED}DOWN{RESET}"
        print(f"  {iface['name']:<20} {status_indicator:<20} IPv4: {iface['ipv4']:<18} MAC: {iface['mac']}")

    # Top Processes
    print(f"\n{BOLD}  [ TOP PROCESSES BY CPU ]{RESET}")
    print(f"  {'PID':<8} {'NAME':<25} {'CPU %':<10} {'MEM %'}")
    print(f"  {'─'*6:<8} {'─'*22:<25} {'─'*6:<10} {'─'*6}")
    for proc in report["top_processes"]:
        print(f"  {proc['pid']:<8} {str(proc['name'])[:24]:<25} {proc['cpu_percent']:<10} {round(proc['memory_percent'] or 0, 2)}")

    # Health Flags
    print(f"\n{BOLD}  [ HEALTH FLAGS ]{RESET}")
    if not flags:
        print(f"  {GREEN}✓ No issues detected. System looks healthy.{RESET}")
    else:
        for f in flags:
            color = _flag_color(f.severity)
            print(f"\n  {color}{BOLD}[{f.severity}]{RESET} {f.category}: {f.message}")
            print(f"  {'Recommendation':>16}: {f.recommendation}")

    print(f"\n{BOLD}{divider}{RESET}\n")


def save_text_report(report: dict, flags: list[HealthFlag], status: str, output_dir: str = "reports") -> str:
    """Save a plain text version of the report. Returns the file path."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    hostname = report["system"]["hostname"].replace(" ", "_")
    filepath = os.path.join(output_dir, f"{hostname}_{timestamp}.txt")

    s = report["system"]
    cpu = report["cpu"]
    mem = report["memory"]

    lines = [
        "=" * 58,
        "  SysReport — System Information & Health Check",
        "=" * 58,
        f"  Generated : {report['generated_at']}",
        f"  Status    : {status}",
        "=" * 58,
        "",
        "[ SYSTEM ]",
        f"  Hostname     : {s['hostname']}",
        f"  OS           : {s['os']}",
        f"  Architecture : {s['architecture']}",
        f"  Processor    : {s['processor']}",
        f"  Boot Time    : {s['boot_time']}",
        f"  Uptime       : {s['uptime']}",
        "",
        "[ CPU ]",
        f"  Cores    : {cpu['physical_cores']} physical / {cpu['logical_cores']} logical",
        f"  Usage    : {cpu['usage_percent']}%",
        f"  Freq     : {cpu['freq_current_mhz']} MHz",
        "",
        "[ MEMORY ]",
        f"  RAM  : {mem['ram_used_gb']} / {mem['ram_total_gb']} GB ({mem['ram_percent']}%)",
        f"  Swap : {mem['swap_used_gb']} / {mem['swap_total_gb']} GB ({mem['swap_percent']}%)",
        "",
        "[ DISK ]",
    ]

    for disk in report["disks"]:
        lines.append(f"  {disk['mountpoint']} — {disk['used_gb']}/{disk['total_gb']} GB ({disk['percent']}%)")

    lines += ["", "[ NETWORK ]"]
    for iface in report["network"]:
        up = "UP" if iface["is_up"] else "DOWN"
        lines.append(f"  {iface['name']:<20} {up:<6} IPv4: {iface['ipv4']}")

    lines += ["", "[ HEALTH FLAGS ]"]
    if not flags:
        lines.append("  No issues detected.")
    else:
        for f in flags:
            lines.append(f"\n  [{f.severity}] {f.category}: {f.message}")
            lines.append(f"  Recommendation: {f.recommendation}")

    lines.append("\n" + "=" * 58)

    with open(filepath, "w") as fp:
        fp.write("\n".join(lines))

    return filepath


def save_json_report(report: dict, flags: list[HealthFlag], status: str, output_dir: str = "reports") -> str:
    """Save report as JSON. Returns the file path."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    hostname = report["system"]["hostname"].replace(" ", "_")
    filepath = os.path.join(output_dir, f"{hostname}_{timestamp}.json")

    output = {
        **report,
        "health_status": status,
        "flags": [
            {
                "severity": f.severity,
                "category": f.category,
                "message": f.message,
                "recommendation": f.recommendation,
            }
            for f in flags
        ],
    }

    with open(filepath, "w") as fp:
        json.dump(output, fp, indent=2)

    return filepath

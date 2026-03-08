"""
collector.py - Gather system information using psutil and platform
"""

import platform
import socket
import datetime
import psutil


def get_system_info():
    """Collect basic OS and machine info."""
    uname = platform.uname()
    boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.datetime.now() - boot_time

    hours, remainder = divmod(int(uptime.total_seconds()), 3600)
    minutes, seconds = divmod(remainder, 60)

    return {
        "hostname":     socket.gethostname(),
        "os":           f"{uname.system} {uname.release}",
        "version":      uname.version,
        "architecture": uname.machine,
        "processor":    uname.processor or "N/A",
        "boot_time":    boot_time.strftime("%Y-%m-%d %H:%M:%S"),
        "uptime":       f"{hours}h {minutes}m {seconds}s",
    }


def get_cpu_info():
    """Collect CPU usage and core info."""
    freq = psutil.cpu_freq()
    return {
        "physical_cores":  psutil.cpu_count(logical=False),
        "logical_cores":   psutil.cpu_count(logical=True),
        "usage_percent":   psutil.cpu_percent(interval=1),
        "freq_current_mhz": round(freq.current, 1) if freq else "N/A",
        "freq_max_mhz":     round(freq.max, 1) if freq else "N/A",
    }


def get_memory_info():
    """Collect RAM and swap usage."""
    ram = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "ram_total_gb":   round(ram.total / (1024 ** 3), 2),
        "ram_used_gb":    round(ram.used / (1024 ** 3), 2),
        "ram_free_gb":    round(ram.available / (1024 ** 3), 2),
        "ram_percent":    ram.percent,
        "swap_total_gb":  round(swap.total / (1024 ** 3), 2),
        "swap_used_gb":   round(swap.used / (1024 ** 3), 2),
        "swap_percent":   swap.percent,
    }


def get_disk_info():
    """Collect disk usage for all mounted partitions."""
    disks = []
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disks.append({
                "device":      partition.device,
                "mountpoint":  partition.mountpoint,
                "fstype":      partition.fstype,
                "total_gb":    round(usage.total / (1024 ** 3), 2),
                "used_gb":     round(usage.used / (1024 ** 3), 2),
                "free_gb":     round(usage.free / (1024 ** 3), 2),
                "percent":     usage.percent,
            })
        except PermissionError:
            # Some partitions (like CD drives) may not be accessible
            continue
    return disks


def get_network_info():
    """Collect network interface addresses."""
    interfaces = []
    addrs = psutil.net_if_addrs()
    stats = psutil.net_if_stats()

    for iface_name, addr_list in addrs.items():
        ipv4 = next((a.address for a in addr_list if str(a.family) in ("AddressFamily.AF_INET", "2")), "N/A")
        mac  = next((a.address for a in addr_list if str(a.family) in ("AddressFamily.AF_LINK", "17", "-1")), "N/A")
        is_up = stats[iface_name].isup if iface_name in stats else False

        interfaces.append({
            "name":   iface_name,
            "ipv4":   ipv4,
            "mac":    mac,
            "is_up":  is_up,
        })

    return interfaces


def get_top_processes(n=5):
    """Return the top N processes by CPU usage."""
    processes = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # Sort by CPU usage descending
    processes.sort(key=lambda p: p["cpu_percent"] or 0, reverse=True)
    return processes[:n]


def collect_all():
    """Run all collectors and return a single report dict."""
    return {
        "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "system":       get_system_info(),
        "cpu":          get_cpu_info(),
        "memory":       get_memory_info(),
        "disks":        get_disk_info(),
        "network":      get_network_info(),
        "top_processes": get_top_processes(),
    }

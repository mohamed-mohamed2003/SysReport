# 🖥️ SysReport

A Python command-line tool that collects system information and flags potential health issues on any Windows, macOS, or Linux machine.

Built to practice working with system-level data — the kind of information IT support techs check daily when troubleshooting hardware and performance issues.

---

## What It Does

- **System info** — hostname, OS, architecture, processor, uptime
- **CPU** — core count, clock speed, current usage with a visual bar
- **Memory** — RAM and swap usage with visual bars
- **Disk** — usage per partition with free space warnings
- **Network** — all interfaces, IP addresses, MAC addresses, up/down status
- **Top processes** — top 5 processes by CPU usage
- **Health flags** — automatically warns about high CPU, RAM, disk usage with remediation advice
- **Report saving** — export as `.txt` or `.json` for documentation or further processing

---

## Why I Built This

IT support involves a lot of "what's going on with this machine?" moments. Tools like Task Manager and `systeminfo` give you pieces of the picture — I built this to pull everything into one place and automatically flag anything that looks wrong, which is closer to how real monitoring tools like Nagios or Datadog work.

---

## Requirements

- Python 3.8+
- `psutil` library

```bash
pip install psutil
```

---

## Usage

```bash
# Run and print to terminal
python main.py

# Save as a text file
python main.py --save text

# Save as JSON (useful for parsing or logging)
python main.py --save json

# Save both formats
python main.py --save both

# Save to a custom folder
python main.py --save both --output-dir my_reports

# Quiet mode — save without printing to terminal
python main.py --quiet --save json
```

---

## Sample Output

![Demo](demo.png)
![Demo](demo2.png)

---

## Health Flags

SysReport automatically checks for:

| Check | Threshold | Severity |
|-------|-----------|----------|
| CPU usage | > 85% | WARNING |
| RAM usage | > 85% | WARNING |
| Swap usage | > 50% | WARNING |
| Disk usage | > 85% | WARNING |
| Disk usage | > 95% | WARNING (critical) |
| Interface down with IP assigned | — | INFO |

If any WARNING flags are found, the tool exits with code 1 — making it easy to plug into monitoring scripts or CI pipelines.

---

## Project Structure

```
sysreport/
├── main.py        # CLI entry point and argument parsing
├── collector.py   # Gathers all system data using psutil
├── checks.py      # Health check rules and flag generation
├── reporter.py    # Terminal output and file report generation
├── reports/       # Auto-created folder for saved reports
└── README.md
```

---

## What I Learned

- Using `psutil` to access real system data (CPU, RAM, disk, network, processes)
- How IT monitoring tools detect and report on system health
- Structuring a multi-module Python project with clean separation of concerns
- Generating reports programmatically in multiple formats (terminal, text, JSON)
- How exit codes can signal health status to other scripts or monitoring systems

---

## Possible Next Steps

- [ ] Email alert when WARNING flags are detected
- [ ] Schedule automatic reports with `cron` (Linux) or Task Scheduler (Windows)
- [ ] Track metrics over time and compare against previous reports
- [ ] HTML report with charts using matplotlib

---

## License

MIT License

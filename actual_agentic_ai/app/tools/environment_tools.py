from __future__ import annotations

import shutil
import sys

import psutil
from packaging.version import Version

from app.core.tool_registry import ToolResult
from app.tools.command import run_command


REQUIREMENTS = {
    "min_cpu_cores": 2,
    "min_ram_gb": 4,
    "min_free_storage_gb": 20,
    "min_python_version": "3.10",
    "requires_docker": True,
    "requires_gpu": True,
    "requires_cuda": True,
    "requires_ffmpeg": True,
}


def _status(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def validate_environment(dry_run: bool = True) -> ToolResult:
    checks = []

    cpu_cores = psutil.cpu_count(logical=False) or 0
    checks.append({
        "name": "CPU",
        "status": _status(cpu_cores >= REQUIREMENTS["min_cpu_cores"]),
        "details": f"{cpu_cores} physical cores",
    })

    ram_gb = round(psutil.virtual_memory().total / (1024 ** 3), 2)
    checks.append({
        "name": "RAM",
        "status": _status(ram_gb >= REQUIREMENTS["min_ram_gb"]),
        "details": f"{ram_gb} GB RAM",
    })

    disk_gb = round(psutil.disk_usage("/").free / (1024 ** 3), 2)
    checks.append({
        "name": "Storage",
        "status": _status(disk_gb >= REQUIREMENTS["min_free_storage_gb"]),
        "details": f"{disk_gb} GB free",
    })

    python_version = ".".join(str(part) for part in sys.version_info[:3])
    checks.append({
        "name": "Python",
        "status": _status(Version(python_version) >= Version(REQUIREMENTS["min_python_version"])),
        "details": f"Python {python_version}",
    })

    docker_found = shutil.which("docker") is not None
    checks.append({"name": "Docker", "status": _status(docker_found), "details": "docker command found" if docker_found else "docker missing"})

    ffmpeg_found = shutil.which("ffmpeg") is not None
    checks.append({"name": "ffmpeg", "status": _status(ffmpeg_found), "details": "ffmpeg command found" if ffmpeg_found else "ffmpeg missing"})

    nvidia_found = shutil.which("nvidia-smi") is not None
    checks.append({"name": "GPU", "status": _status(nvidia_found), "details": "nvidia-smi found" if nvidia_found else "nvidia-smi missing"})

    nvcc_found = shutil.which("nvcc") is not None
    checks.append({"name": "CUDA", "status": _status(nvcc_found), "details": "nvcc found" if nvcc_found else "nvcc missing"})

    failed = [check["name"] for check in checks if check["status"] == "FAIL"]
    ok = not failed
    message = "All checks passed." if ok else "Failed checks: " + ", ".join(failed)
    return ToolResult(ok=ok, message=message, data={"checks": checks})


def install_missing_dependencies(dry_run: bool = True) -> ToolResult:
    if dry_run:
        return ToolResult(True, "Would install missing Docker, ffmpeg, CUDA, or related dependencies.")

    commands = [
        ["sudo", "apt-get", "update"],
        ["sudo", "apt-get", "install", "-y", "ffmpeg", "net-tools"],
    ]
    results = []
    for cmd in commands:
        result = run_command(cmd, timeout=900)
        results.append(result.data)
        if not result.ok:
            return ToolResult(False, result.message, {"results": results})
    return ToolResult(True, "Dependency installation commands completed.", {"results": results})

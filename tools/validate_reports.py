#!/usr/bin/env python3
"""Validate structured community reports without external dependencies."""
from __future__ import annotations
import argparse
from datetime import datetime
import json
import math
from pathlib import Path, PurePosixPath
import re
import sys

LOGIN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
SUBMISSION_ID = re.compile(r"^[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}$")
ALLOWED_TOP = {"schema_version", "submission_id", "owner", "collected_at_utc", "environment", "software", "test", "result", "metrics", "graphics_diagnostics"}

def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)

def object_field(obj, key, required, errors, where):
    value = obj.get(key) if isinstance(obj, dict) else None
    require(isinstance(value, dict), f"{where}.{key} deve ser objeto", errors)
    if not isinstance(value, dict):
        return {}
    missing = set(required) - value.keys()
    require(not missing, f"{where}.{key} faltando: {', '.join(sorted(missing))}", errors)
    return value

def check_keys(obj, allowed, where, errors):
    if isinstance(obj, dict):
        extra = obj.keys() - set(allowed)
        require(not extra, f"campos não permitidos em {where}: {', '.join(sorted(extra))}", errors)

def validate_report(path: Path, expected_owner: str, repo_root: Path) -> list[str]:
    errors: list[str] = []
    rel = path.as_posix()
    parts = PurePosixPath(rel).parts
    require(len(parts) == 5 and parts[0] == "submissions" and parts[4] == "report.json", f"caminho inválido: {rel}", errors)
    if len(parts) != 5 or parts[0] != "submissions" or parts[4] != "report.json":
        return errors
    folder_owner, folder_month, folder_id = parts[1], parts[2], parts[3]
    require(bool(LOGIN.fullmatch(folder_owner)), f"login inválido no caminho: {folder_owner}", errors)
    require(folder_owner.lower() == expected_owner.lower(), f"a pasta {folder_owner} não pertence ao autor do PR {expected_owner}", errors)
    absolute = (repo_root / Path(*parts)).resolve()
    require(absolute.is_relative_to(repo_root.resolve()), f"caminho fora do repositório: {rel}", errors)
    if not absolute.exists():
        errors.append(f"arquivo não encontrado: {rel}")
        return errors
    require(absolute.stat().st_size <= 65536, f"arquivo excede 64 KiB: {rel}", errors)
    if absolute.stat().st_size > 65536:
        return errors
    try:
        data = json.loads(absolute.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"JSON inválido em {rel}: {exc}"]
    require(isinstance(data, dict), "relatório deve ser objeto JSON", errors)
    if not isinstance(data, dict):
        return errors
    check_keys(data, ALLOWED_TOP, "report", errors)
    required_top = {"schema_version", "submission_id", "owner", "collected_at_utc", "environment", "software", "test", "result"}
    require(not (required_top - data.keys()), f"campos obrigatórios ausentes: {', '.join(sorted(required_top - data.keys()))}", errors)
    require(data.get("schema_version") == "1.0", "schema_version deve ser 1.0", errors)
    sid = data.get("submission_id", "")
    require(isinstance(sid, str) and bool(SUBMISSION_ID.fullmatch(sid)), "submission_id inválido", errors)
    require(sid == folder_id, "submission_id não coincide com a pasta", errors)
    owner = object_field(data, "owner", {"github_login"}, errors, "report")
    check_keys(owner, {"github_login"}, "owner", errors)
    login = owner.get("github_login", "")
    require(isinstance(login, str) and bool(LOGIN.fullmatch(login)), "owner.github_login inválido", errors)
    if isinstance(login, str):
        require(login.lower() == folder_owner.lower(), "owner.github_login não coincide com a pasta", errors)
        require(login.lower() == expected_owner.lower(), "owner.github_login não coincide com o autor do PR", errors)
    stamp = data.get("collected_at_utc", "")
    parsed = None
    if isinstance(stamp, str):
        try:
            require(stamp.endswith("Z"), "collected_at_utc deve terminar em Z (UTC)", errors)
            parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        except ValueError:
            errors.append("collected_at_utc não é ISO-8601 válido")
    else:
        errors.append("collected_at_utc deve ser texto")
    if parsed is not None:
        require(parsed.strftime("%Y-%m") == folder_month, "mês da pasta não coincide com collected_at_utc", errors)
        require(folder_month[:4].isdigit() and len(folder_month) == 7 and folder_month[4] == "-", "pasta de mês deve ser YYYY-MM", errors)
    env = object_field(data, "environment", {"device_class", "os", "cpu", "memory", "gpu"}, errors, "report")
    check_keys(env, {"device_class", "device_model", "soc_model", "os", "cpu", "memory", "gpu"}, "environment", errors)
    require(env.get("device_class") in {"windows_pc", "linux_pc", "mac_pc", "android_phone", "other"}, "environment.device_class inválido", errors)
    os_data = object_field(env, "os", {"name", "version", "architecture"}, errors, "environment")
    check_keys(os_data, {"name", "version", "architecture"}, "environment.os", errors)
    require(os_data.get("name") in {"windows", "linux", "macos", "android", "other"}, "environment.os.name inválido", errors)
    require(os_data.get("architecture") in {"x86_64", "arm64", "other"}, "environment.os.architecture inválida", errors)
    cpu = object_field(env, "cpu", {"vendor", "model", "physical_cores", "logical_cores"}, errors, "environment")
    check_keys(cpu, {"vendor", "model", "physical_cores", "logical_cores"}, "environment.cpu", errors)
    for key in ("vendor", "model"):
        require(isinstance(cpu.get(key), str) and 0 < len(cpu[key]) <= 120, f"CPU.{key} obrigatório", errors)
    for key in ("physical_cores", "logical_cores"):
        require(isinstance(cpu.get(key), int) and 1 <= cpu[key] <= 1024, f"CPU.{key} deve ser inteiro positivo", errors)
    memory = object_field(env, "memory", {"system_ram_mb", "gpu_memory_type"}, errors, "environment")
    check_keys(memory, {"system_ram_mb", "gpu_memory_type", "gpu_memory_mb"}, "environment.memory", errors)
    require(isinstance(memory.get("system_ram_mb"), int) and 256 <= memory.get("system_ram_mb", 0) <= 4194304, "RAM total inválida", errors)
    require(memory.get("gpu_memory_type") in {"dedicated", "shared", "unified"}, "tipo de memória da GPU inválido", errors)
    gpu = object_field(env, "gpu", {"vendor", "model", "driver_version", "graphics_api", "api_version"}, errors, "environment")
    check_keys(gpu, {"vendor", "model", "driver_version", "graphics_api", "api_version"}, "environment.gpu", errors)
    for key in ("vendor", "model", "driver_version", "api_version"):
        require(isinstance(gpu.get(key), str) and 0 < len(gpu[key]) <= 120, f"GPU.{key} obrigatório", errors)
    require(gpu.get("graphics_api") in {"d3d12", "vulkan", "metal", "opengl", "other"}, "GPU.graphics_api inválida", errors)
    software = object_field(data, "software", {"project_revision", "harness_version", "test_subject"}, errors, "report")
    check_keys(software, {"project_revision", "harness_version", "test_subject", "build_label"}, "software", errors)
    require(software.get("test_subject") in {"hardware_inventory", "android_poc", "compatibility_harness", "authorized_game_session"}, "software.test_subject inválido", errors)
    test = object_field(data, "test", {"scenario_id", "duration_seconds", "resolution"}, errors, "report")
    check_keys(test, {"scenario_id", "duration_seconds", "resolution", "quality_preset", "notes"}, "test", errors)
    require(isinstance(test.get("scenario_id"), str) and 1 <= len(test["scenario_id"]) <= 64, "test.scenario_id obrigatório", errors)
    duration = test.get("duration_seconds")
    require(isinstance(duration, (int, float)) and math.isfinite(duration) and 0 <= duration <= 86400, "duration_seconds inválido", errors)
    resolution = object_field(test, "resolution", {"width", "height"}, errors, "test")
    check_keys(resolution, {"width", "height"}, "test.resolution", errors)
    for key in ("width", "height"):
        require(isinstance(resolution.get(key), int) and 1 <= resolution.get(key, 0) <= 16384, f"resolution.{key} inválida", errors)
    result = object_field(data, "result", {"outcome", "execution_stage"}, errors, "report")
    check_keys(result, {"outcome", "execution_stage", "failure_category", "exit_code"}, "result", errors)
    require(result.get("outcome") in {"success", "failed", "incomplete"}, "result.outcome inválido", errors)
    require(result.get("execution_stage") in {"inventory", "launch_attempted", "first_frame", "steady_state", "crashed"}, "result.execution_stage inválido", errors)
    if "metrics" in data:
        metrics = data["metrics"]
        require(isinstance(metrics, dict), "metrics deve ser objeto", errors)
        check_keys(metrics, {"average_fps", "one_percent_low_fps", "frame_time_p50_ms", "frame_time_p95_ms", "frame_time_p99_ms", "cpu_usage_percent", "gpu_usage_percent", "peak_process_ram_mb", "temperature_c"}, "metrics", errors)
        if isinstance(metrics, dict):
            bounds = {"average_fps": (0, 1000), "one_percent_low_fps": (0, 1000), "frame_time_p50_ms": (0, 60000), "frame_time_p95_ms": (0, 60000), "frame_time_p99_ms": (0, 60000), "cpu_usage_percent": (0, 100), "gpu_usage_percent": (0, 100), "peak_process_ram_mb": (0, 4194304), "temperature_c": (-20, 150)}
            for key, value in metrics.items():
                low, high = bounds.get(key, (0, -1))
                require(isinstance(value, (int, float)) and math.isfinite(value) and low <= value <= high, f"metrics.{key} fora do limite", errors)
    if "graphics_diagnostics" in data:
        gfx = data["graphics_diagnostics"]
        require(isinstance(gfx, dict), "graphics_diagnostics deve ser objeto", errors)
        check_keys(gfx, {"validation_error_count", "device_lost_count", "error_codes"}, "graphics_diagnostics", errors)
        if isinstance(gfx, dict):
            for key in ("validation_error_count", "device_lost_count"):
                if key in gfx:
                    require(isinstance(gfx[key], int) and 0 <= gfx[key] <= 1000000, f"graphics_diagnostics.{key} inválido", errors)
            if "error_codes" in gfx:
                codes = gfx["error_codes"]
                require(isinstance(codes, list) and len(codes) <= 32 and all(isinstance(x, str) and len(x) <= 80 for x in codes), "graphics_diagnostics.error_codes inválido", errors)
    return errors

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--owner", required=True, help="login do autor do pull request")
    parser.add_argument("--files-from", help="arquivo com caminhos relativos alterados, um por linha")
    parser.add_argument("--files", nargs="*", default=[], help="caminhos relativos para validar localmente")
    args = parser.parse_args()
    if not LOGIN.fullmatch(args.owner):
        print("login do autor inválido", file=sys.stderr)
        return 2
    paths = list(args.files)
    if args.files_from:
        paths.extend(Path(args.files_from).read_text(encoding="utf-8").splitlines())
    paths = [p for p in paths if p.strip()]
    if not paths:
        print("Nenhum relatório foi fornecido.", file=sys.stderr)
        return 2
    root = Path.cwd().resolve()
    errors: list[str] = []
    for item in paths:
        normalized = item.replace("\\", "/")
        if normalized.startswith("submissions/") and not normalized.endswith("/report.json"):
            errors.append(f"somente report.json é aceito em submissions/: {normalized}")
            continue
        errors.extend(validate_report(Path(normalized), args.owner, root))
    if errors:
        for error in errors:
            print(f"ERRO: {error}", file=sys.stderr)
        return 1
    print(f"Relatórios válidos: {len(paths)}; autor verificado: {args.owner}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

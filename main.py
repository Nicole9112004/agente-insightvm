from __future__ import annotations

import argparse
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

from agents.unified_agent import UnifiedAgent
from models.normalize import normalize_unified
from reports.assets_export import build_assets_table, write_assets_csv, write_assets_json


def setup_logging(level: str, log_file: Optional[str]) -> None:
    lvl = getattr(logging, level.upper(), logging.INFO)
    root = logging.getLogger()
    root.setLevel(lvl)

    fmt = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    root.addHandler(sh)

    if log_file:
        fh = RotatingFileHandler(log_file, maxBytes=2_000_000, backupCount=3, encoding="utf-8")
        fh.setFormatter(fmt)
        root.addHandler(fh)


def save_json(path: str, data: dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Agente InsightVM (sin OpenVAS) + export de tabla de assets")

    p.add_argument("--env", default=".env", help="Ruta del archivo .env (default: .env)")
    p.add_argument("--output", default="security_data.json", help="Salida JSON cruda")
    p.add_argument("--normalized-output", default="security_data_normalized.json", help="Salida JSON normalizada")

    p.add_argument("--assets-csv", default="assets_table.csv", help="CSV tipo tabla de assets")
    p.add_argument("--assets-json", default="assets_table.json", help="JSON tipo tabla de assets")
    p.add_argument("--export-assets", action="store_true", help="Generar assets_table.csv y assets_table.json")

    p.add_argument("--page-size", type=int, default=200, help="Tamaño de página para InsightVM /assets y /vulnerabilities")
    p.add_argument("--insight-timeout", type=int, default=None, help="Override INSIGHTVM_TIMEOUT")
    p.add_argument("--insight-verify-ssl", choices=["true", "false"], default=None,
                   help="Override INSIGHTVM_VERIFY_SSL (true/false)")

    p.add_argument("--log-level", default="INFO", help="DEBUG/INFO/WARNING/ERROR")
    p.add_argument("--log-file", default=None, help="Archivo de log (opcional)")
    p.add_argument("--summary", action="store_true", help="Imprime resumen final")

    return p


def main() -> None:
    args = build_parser().parse_args()
    setup_logging(args.log_level, args.log_file)
    log = logging.getLogger("main")

    env_path = Path(args.env)
    load_dotenv(dotenv_path=env_path, override=True)
    log.info("Cargado .env desde: %s", env_path.resolve())

    agent = UnifiedAgent()  # SOLO InsightVM
    raw = agent.run(
        page_size=args.page_size,
        insight_timeout=args.insight_timeout,
        insight_verify_ssl=args.insight_verify_ssl,
    )

    save_json(args.output, raw)
    log.info("Guardado JSON crudo: %s", args.output)

    normalized = normalize_unified(raw)
    save_json(args.normalized_output, normalized)
    log.info("Guardado JSON normalizado: %s", args.normalized_output)

    if args.export_assets:
        rows = build_assets_table(normalized.get("insightvm", {}))
        write_assets_csv(args.assets_csv, rows)
        write_assets_json(args.assets_json, rows)
        log.info("Export assets: %s | %s", args.assets_csv, args.assets_json)

    if args.summary:
        ins = normalized.get("insightvm") or {}
        log.info(
            "Resumen | assets=%s findings=%s errors=%s",
            len(ins.get("assets") or []),
            len(ins.get("findings") or []),
            len(ins.get("errors") or []),
        )

    log.info("Finalizado.")


if __name__ == "__main__":
    main()

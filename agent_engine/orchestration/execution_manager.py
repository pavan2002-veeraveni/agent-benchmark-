"""Writes traces and reports to disk, independent of the web backend."""
import json
from pathlib import Path

from ..analytics.comparison import build_comparison, to_csv, to_markdown


def write_reports(results: list[dict], out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    comparison = build_comparison(results)
    (out_dir / "comparison.json").write_text(json.dumps(comparison, indent=2))
    (out_dir / "comparison.csv").write_text(to_csv(comparison))
    (out_dir / "comparison_report.md").write_text(to_markdown(comparison))
    return comparison


def write_trace(result: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2))

#!/usr/bin/env python3
"""Generate keyword documentation for the Browser library with plugins.

Uses Robot Framework's libdoc tool to produce HTML documentation that
includes both built-in Browser keywords and plugin keywords.

Usage:
    python scripts/generate_docs.py src/plugins/example_plugin.py
    python scripts/generate_docs.py src/plugins/example_plugin.py --output docs/Browser.html
    python scripts/generate_docs.py --help
"""

import argparse
import logging
import subprocess
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def generate_docs(
    plugin_paths: list[Path],
    output_path: Path,
) -> None:
    """Generate Browser library documentation including plugin keywords.

    Args:
        plugin_paths: List of paths to plugin Python files.
        output_path: Path for the output HTML documentation file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    plugins_str = ",".join(str(p.resolve()) for p in plugin_paths)
    lib_spec = f"Browser::plugins={plugins_str}"

    logger.info(f"Generating docs for: {lib_spec}")
    logger.info(f"Output: {output_path}")

    cmd = [
        sys.executable, "-m", "robot.libdoc",
        lib_spec,
        str(output_path),
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
        )
        if result.stdout:
            logger.info(result.stdout.strip())
        logger.info(f"Documentation generated: {output_path}")
    except subprocess.CalledProcessError as e:
        logger.error(f"libdoc failed with exit code {e.returncode}")
        if e.stdout:
            logger.error(f"stdout: {e.stdout}")
        if e.stderr:
            logger.error(f"stderr: {e.stderr}")
        sys.exit(1)
    except FileNotFoundError:
        logger.error(
            "Robot Framework not found. Install with: pip install robotframework"
        )
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "plugin_paths",
        type=Path,
        nargs="+",
        help="Path(s) to plugin Python file(s) to include in documentation.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("docs/Browser.html"),
        help="Output path for the generated HTML documentation. Default: docs/Browser.html",
    )
    args = parser.parse_args()

    for p in args.plugin_paths:
        if not p.exists():
            logger.error(f"Plugin file not found: {p}")
            sys.exit(1)

    generate_docs(
        plugin_paths=args.plugin_paths,
        output_path=args.output,
    )


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Validate a Browser library plugin for structural correctness.

Checks that a Python plugin file and optional JavaScript extension follow
the conventions required by the Browser library plugin API.

Usage:
    python scripts/validate_plugin.py src/plugins/example_plugin.py
    python scripts/validate_plugin.py src/plugins/example_plugin.py --js src/js_extensions/example_extension.js
    python scripts/validate_plugin.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.plugin_helpers import validate_js_extension, validate_plugin_class

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "plugin_path",
        type=Path,
        help="Path to the Python plugin file to validate.",
    )
    parser.add_argument(
        "--js",
        type=Path,
        default=None,
        dest="js_path",
        help="Path to an optional JavaScript extension file to validate.",
    )
    args = parser.parse_args()

    all_errors: list[str] = []

    logger.info(f"Validating plugin: {args.plugin_path}")
    plugin_errors = validate_plugin_class(args.plugin_path)
    if plugin_errors:
        logger.error(f"Plugin validation failed with {len(plugin_errors)} error(s):")
        for err in plugin_errors:
            logger.error(f"  - {err}")
        all_errors.extend(plugin_errors)
    else:
        logger.info("Plugin validation passed.")

    if args.js_path:
        logger.info(f"Validating JS extension: {args.js_path}")
        js_errors = validate_js_extension(args.js_path)
        if js_errors:
            logger.error(f"JS validation failed with {len(js_errors)} error(s):")
            for err in js_errors:
                logger.error(f"  - {err}")
            all_errors.extend(js_errors)
        else:
            logger.info("JS extension validation passed.")

    if all_errors:
        logger.error(f"\nValidation failed: {len(all_errors)} total error(s) found.")
        sys.exit(1)
    else:
        logger.info("\nAll validations passed successfully.")
        sys.exit(0)


if __name__ == "__main__":
    main()

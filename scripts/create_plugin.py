#!/usr/bin/env python3
"""Generate scaffolding for a new Browser library plugin.

Creates a Python plugin class file and optionally a JavaScript extension
module, pre-populated with the correct structure, imports, and decorators.

Usage:
    python scripts/create_plugin.py MyPlugin
    python scripts/create_plugin.py MyPlugin --output-dir ./my_plugins
    python scripts/create_plugin.py MyPlugin --with-js-extension
    python scripts/create_plugin.py MyPlugin --help
"""

import argparse
import logging
from pathlib import Path
from textwrap import dedent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

PYTHON_PLUGIN_TEMPLATE = '''\
"""Browser library plugin: {class_name}.

{description}

Usage in Robot Framework:
    Library    Browser    plugins=${{CURDIR}}/{filename}
"""

from pathlib import Path
from typing import Any

from robot.api import logger
from robot.api.deco import keyword
from robot.utils import DotDict

from Browser import Browser
from Browser.base.librarycomponent import LibraryComponent


class {class_name}(LibraryComponent):
    """{class_name} plugin for the Browser library.

    {description}

    Import with:
        Library    Browser    plugins=${{CURDIR}}/{filename}
    """

    def __init__(self, library: Browser{init_extra_params}) -> None:
        """Initialize the plugin.

        Args:
            library: The Browser library instance, injected by PluginParser.{init_extra_docs}
        """
        super().__init__(library){init_js_body}

    @keyword(tags=("Plugin",))
    def {keyword_name}(self) -> str:
        """Example keyword from {class_name} plugin.

        Returns:
            A greeting string.

        Example:
            | ${{result}}= | {keyword_display_name} |
            | Should Not Be Empty | ${{result}} |
        """
        title = self.library.get_title()
        logger.info(f"Current page title: {{title}}")
        return f"Hello from {class_name}! Page title is: {{title}}"
'''

JS_EXTENSION_TEMPLATE = '''\
/**
 * JavaScript extension for {class_name} plugin.
 *
 * CommonJS module with async functions callable from the Python plugin
 * via self.call_js_keyword().
 *
 * Reserved parameters (auto-injected at runtime):
 *   page, logger, context, browser, playwright
 */

/**
 * Example JS keyword function.
 *
 * @param {{string}} selector - CSS selector for the target element.
 * @param {{Function}} logger - Logging callback injected by Browser library.
 * @param {{import('playwright').Page}} page - Playwright Page object.
 * @returns {{Promise<string>}} The inner text of the element.
 */
async function getElementText(selector, logger, page) {{
    logger(`Getting text for '${{selector}}'`);
    const element = await page.$(selector);
    if (!element) {{
        throw new Error(`Element not found: ${{selector}}`);
    }}
    const text = await element.innerText();
    logger(`Element text: ${{text}}`);
    return text;
}}

exports.__esModule = true;
exports.getElementText = getElementText;
'''

ROBOT_TEST_TEMPLATE = '''\
*** Settings ***
Library     Browser    plugins=${{CURDIR}}/../src/plugins/{filename}
Suite Setup    New Browser    chromium    headless=true
Suite Teardown    Close Browser    ALL

*** Test Cases ***
Test {class_name} Example Keyword
    New Context
    New Page    https://example.com
    ${{result}}=    {keyword_display_name}
    Should Not Be Empty    ${{result}}
'''


def create_plugin(
    name: str,
    output_dir: Path,
    with_js: bool = False,
    description: str = "Custom plugin extending Browser library keywords.",
) -> None:
    """Generate plugin scaffolding files.

    Args:
        name: Plugin class name (PascalCase).
        output_dir: Directory to write generated files into.
        with_js: Whether to include a JS extension stub.
        description: Short description for the plugin docstring.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{name}.py"
    js_filename = f"{name.lower()}_extension.js"

    # Convert PascalCase to space-separated for RF keyword display
    keyword_name = f"{name.lower()}_example"
    keyword_display_name = f"{name} Example"

    init_extra_params = ""
    init_extra_docs = ""
    init_js_body = ""

    if with_js:
        init_js_body = dedent(f"""
        js_path = Path(__file__).parent / "{js_filename}"
        if js_path.exists():
            self.initialize_js_extension(js_path)
            logger.info(f"Loaded JS extension from {{js_path}}")""")

    plugin_content = PYTHON_PLUGIN_TEMPLATE.format(
        class_name=name,
        filename=filename,
        description=description,
        keyword_name=keyword_name,
        keyword_display_name=keyword_display_name,
        init_extra_params=init_extra_params,
        init_extra_docs=init_extra_docs,
        init_js_body=init_js_body,
    )

    plugin_path = output_dir / filename
    plugin_path.write_text(plugin_content)
    logger.info(f"Created plugin: {plugin_path}")

    if with_js:
        js_content = JS_EXTENSION_TEMPLATE.format(class_name=name)
        js_path = output_dir / js_filename
        js_path.write_text(js_content)
        logger.info(f"Created JS extension: {js_path}")

    # Create test file
    test_dir = output_dir.parent / "tests"
    test_dir.mkdir(parents=True, exist_ok=True)
    test_content = ROBOT_TEST_TEMPLATE.format(
        class_name=name,
        filename=filename,
        keyword_display_name=keyword_display_name,
    )
    test_path = test_dir / f"test_{name.lower()}.robot"
    test_path.write_text(test_content)
    logger.info(f"Created test suite: {test_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "name",
        help="Plugin class name in PascalCase (e.g., MyCustomPlugin).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("src/plugins"),
        help="Directory to create plugin files in. Default: src/plugins",
    )
    parser.add_argument(
        "--with-js-extension",
        action="store_true",
        default=False,
        help="Include a JavaScript extension module stub.",
    )
    parser.add_argument(
        "--description",
        type=str,
        default="Custom plugin extending Browser library keywords.",
        help="Short description for the plugin docstring.",
    )
    args = parser.parse_args()

    logger.info(f"Creating plugin '{args.name}'...")
    create_plugin(
        name=args.name,
        output_dir=args.output_dir,
        with_js=args.with_js_extension,
        description=args.description,
    )
    logger.info("Plugin scaffolding complete!")


if __name__ == "__main__":
    main()

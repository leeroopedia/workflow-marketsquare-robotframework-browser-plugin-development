"""Example Browser library plugin demonstrating all plugin capabilities.

This module shows how to create a plugin that:
- Inherits from LibraryComponent
- Exposes keywords with the @keyword decorator
- Calls existing Browser library keywords
- Integrates a JavaScript extension for direct Playwright access
- Uses gRPC for low-level Playwright communication

Usage in Robot Framework:
    Library    Browser    plugins=${CURDIR}/example_plugin.py
"""

import json
from pathlib import Path
from typing import Any

from robot.api import logger
from robot.api.deco import keyword
from robot.utils import DotDict

from Browser import Browser
from Browser.base.librarycomponent import LibraryComponent


class ExamplePlugin(LibraryComponent):
    """A reference plugin demonstrating the Browser library plugin API.

    This plugin adds three keywords:
    - ``Mouse Wheel``: Scrolls the page using a custom JS extension
    - ``Get Location Object``: Returns the current page location as a dict
    - ``Get Page Metadata``: Extracts page metadata using Evaluate JavaScript

    Import with:
        Library    Browser    plugins=${CURDIR}/example_plugin.py
    """

    def __init__(self, library: Browser) -> None:
        """Initialize the plugin with the Browser library instance.

        Args:
            library: The Browser library instance, injected by PluginParser.
        """
        super().__init__(library)
        js_extension_path = Path(__file__).parent.parent / "js_extensions" / "example_extension.js"
        if js_extension_path.exists():
            self.initialize_js_extension(js_extension_path)
            logger.info(f"Loaded JS extension from {js_extension_path}")

    @keyword(tags=("Plugin", "Interaction"))
    def mouse_wheel(self, x: int, y: int) -> Any:
        """Scroll the page by the given pixel offsets using Playwright mouse.wheel.

        This keyword uses a custom JavaScript extension to call the Playwright
        ``page.mouse.wheel()`` method directly, which is not exposed as a
        built-in Browser library keyword.

        Args:
            x: Horizontal scroll amount in pixels (positive = right).
            y: Vertical scroll amount in pixels (positive = down).

        Returns:
            The current vertical scroll position (scrollTop) after scrolling.

        Example:
            | ${scroll_pos}= | Mouse Wheel | 0 | 500 |
            | Should Be True | ${scroll_pos} > 0 |
        """
        return self.call_js_keyword("mouseWheel", x=x, y=y)

    @keyword(tags=("Plugin", "Getter"))
    def get_location_object(self) -> dict:
        """Return the location object of the current page as a DotDict.

        Uses the Browser library's ``Evaluate JavaScript`` keyword to read
        ``window.location`` and returns it as a Robot Framework DotDict for
        convenient dot-notation access in test data.

        Returns:
            DotDict with keys: href, protocol, host, hostname, port,
            pathname, search, hash, origin.

        Example:
            | ${loc}= | Get Location Object |
            | Should Be Equal | ${loc.protocol} | https: |
            | Should Contain | ${loc.hostname} | example.com |
        """
        location_dict = self.library.evaluate_javascript(None, "window.location")
        logger.info(f"Location object:\n{json.dumps(location_dict, indent=2)}")
        return DotDict(location_dict)

    @keyword(tags=("Plugin", "Getter"))
    def get_page_metadata(self) -> dict:
        """Extract common metadata from the current page.

        Collects the page title, URL, document charset, and viewport
        dimensions using ``Evaluate JavaScript``.

        Returns:
            DotDict with keys: title, url, charset, viewport_width, viewport_height.

        Example:
            | ${meta}= | Get Page Metadata |
            | Should Not Be Empty | ${meta.title} |
            | Should Be True | ${meta.viewport_width} > 0 |
        """
        metadata_js = """() => ({
            title: document.title,
            url: window.location.href,
            charset: document.characterSet,
            viewport_width: window.innerWidth,
            viewport_height: window.innerHeight
        })"""
        result = self.library.evaluate_javascript(None, metadata_js)
        logger.info(f"Page metadata:\n{json.dumps(result, indent=2)}")
        return DotDict(result)

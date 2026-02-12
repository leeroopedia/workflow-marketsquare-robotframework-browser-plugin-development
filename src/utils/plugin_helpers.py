"""Helper utilities for validating and managing Browser library plugins.

Provides functions to validate plugin class structure, verify JavaScript
extension modules, and load configuration.
"""

import ast
import inspect
import logging
import re
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)


def load_plugin_config(config_path: Path | str | None = None) -> dict[str, Any]:
    """Load plugin development configuration from a YAML file.

    Args:
        config_path: Path to the YAML config file. Defaults to
            ``config/plugin_config.yaml`` relative to the project root.

    Returns:
        Configuration dictionary with scaffolding, validation, and
        documentation settings.

    Raises:
        FileNotFoundError: If the config file does not exist.
    """
    if config_path is None:
        config_path = Path(__file__).parent.parent.parent / "config" / "plugin_config.yaml"
    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(config_path) as f:
        return yaml.safe_load(f)


def validate_plugin_class(plugin_path: Path | str) -> list[str]:
    """Validate that a Python file contains a valid Browser library plugin.

    Checks performed:
    - File exists and is a .py file
    - Contains a class that inherits from LibraryComponent
    - The class __init__ accepts a 'library' parameter
    - At least one method is decorated with @keyword

    Args:
        plugin_path: Path to the Python plugin file.

    Returns:
        List of validation error messages. Empty list means the plugin
        is valid.
    """
    plugin_path = Path(plugin_path)
    errors: list[str] = []

    if not plugin_path.exists():
        errors.append(f"Plugin file not found: {plugin_path}")
        return errors

    if plugin_path.suffix != ".py":
        errors.append(f"Plugin file must be a .py file, got: {plugin_path.suffix}")
        return errors

    try:
        tree = ast.parse(plugin_path.read_text())
    except SyntaxError as e:
        errors.append(f"Syntax error in plugin file: {e}")
        return errors

    plugin_classes = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            base_names = []
            for base in node.bases:
                if isinstance(base, ast.Name):
                    base_names.append(base.id)
                elif isinstance(base, ast.Attribute):
                    base_names.append(base.attr)
            if "LibraryComponent" in base_names:
                plugin_classes.append(node)

    if not plugin_classes:
        errors.append(
            "No class inheriting from LibraryComponent found. "
            "Plugin classes must inherit from Browser.base.librarycomponent.LibraryComponent."
        )
        return errors

    for cls in plugin_classes:
        init_method = None
        keyword_methods = []

        for item in cls.body:
            if isinstance(item, ast.FunctionDef):
                if item.name == "__init__":
                    init_method = item
                for decorator in item.decorator_list:
                    dec_name = None
                    if isinstance(decorator, ast.Name):
                        dec_name = decorator.id
                    elif isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Name):
                        dec_name = decorator.func.id
                    if dec_name == "keyword":
                        keyword_methods.append(item.name)

        if init_method is None:
            errors.append(
                f"Class '{cls.name}' is missing __init__ method. "
                "Plugin __init__ must accept a 'library' parameter."
            )
        else:
            args = init_method.args
            param_names = [arg.arg for arg in args.args]
            if len(param_names) < 2 or param_names[1] != "library":
                errors.append(
                    f"Class '{cls.name}' __init__ must accept 'library' as the "
                    f"second parameter (after self). Found parameters: {param_names}"
                )

        if not keyword_methods:
            errors.append(
                f"Class '{cls.name}' has no methods decorated with @keyword. "
                "Plugin must expose at least one keyword."
            )
        else:
            logger.info(
                f"Class '{cls.name}' exposes {len(keyword_methods)} keyword(s): "
                f"{', '.join(keyword_methods)}"
            )

    return errors


def validate_js_extension(js_path: Path | str) -> list[str]:
    """Validate that a JavaScript file is a valid Browser library extension.

    Checks performed:
    - File exists and is a .js file
    - Contains ``exports.__esModule = true``
    - Has at least one function export

    Args:
        js_path: Path to the JavaScript extension file.

    Returns:
        List of validation error messages. Empty list means the extension
        is valid.
    """
    js_path = Path(js_path)
    errors: list[str] = []

    if not js_path.exists():
        errors.append(f"JS extension file not found: {js_path}")
        return errors

    if js_path.suffix != ".js":
        errors.append(f"JS extension must be a .js file, got: {js_path.suffix}")
        return errors

    content = js_path.read_text()

    if "exports.__esModule" not in content:
        errors.append(
            "Missing 'exports.__esModule = true'. "
            "Browser library JS extensions must use CommonJS exports with __esModule flag."
        )

    export_pattern = re.compile(r"exports\.(\w+)\s*=\s*(?!true|false)")
    exports = export_pattern.findall(content)
    non_meta_exports = [e for e in exports if e != "__esModule"]

    if not non_meta_exports:
        errors.append(
            "No function exports found. JS extension must export at least one function "
            "using 'exports.functionName = functionName' pattern."
        )
    else:
        logger.info(
            f"Found {len(non_meta_exports)} JS export(s): {', '.join(non_meta_exports)}"
        )

    if "import " in content and "require(" not in content:
        errors.append(
            "ES module import syntax detected without require(). "
            "Browser library requires CommonJS modules. "
            "Use Babel with @babel/plugin-transform-modules-commonjs to transpile."
        )

    return errors

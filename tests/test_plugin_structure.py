"""Unit tests for plugin validation utilities.

Tests the structural validation of Browser library plugins and
JavaScript extensions without requiring a running Browser library.
"""

import textwrap
from pathlib import Path

import pytest

from src.utils.plugin_helpers import (
    load_plugin_config,
    validate_js_extension,
    validate_plugin_class,
)

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def create_fixtures_dir(tmp_path):
    """Provide a temporary directory for test fixtures."""
    return tmp_path


class TestValidatePluginClass:
    """Tests for validate_plugin_class()."""

    def test_valid_plugin(self, tmp_path: Path):
        plugin = tmp_path / "ValidPlugin.py"
        plugin.write_text(textwrap.dedent("""\
            from robot.api.deco import keyword
            from Browser.base.librarycomponent import LibraryComponent

            class ValidPlugin(LibraryComponent):
                def __init__(self, library):
                    super().__init__(library)

                @keyword
                def my_keyword(self):
                    pass
        """))
        errors = validate_plugin_class(plugin)
        assert errors == []

    def test_missing_file(self, tmp_path: Path):
        errors = validate_plugin_class(tmp_path / "nonexistent.py")
        assert len(errors) == 1
        assert "not found" in errors[0]

    def test_wrong_extension(self, tmp_path: Path):
        txt_file = tmp_path / "plugin.txt"
        txt_file.write_text("not a python file")
        errors = validate_plugin_class(txt_file)
        assert len(errors) == 1
        assert ".py" in errors[0]

    def test_no_library_component_class(self, tmp_path: Path):
        plugin = tmp_path / "BadPlugin.py"
        plugin.write_text(textwrap.dedent("""\
            class BadPlugin:
                def __init__(self):
                    pass
        """))
        errors = validate_plugin_class(plugin)
        assert len(errors) == 1
        assert "LibraryComponent" in errors[0]

    def test_missing_init(self, tmp_path: Path):
        plugin = tmp_path / "NoInit.py"
        plugin.write_text(textwrap.dedent("""\
            from robot.api.deco import keyword
            from Browser.base.librarycomponent import LibraryComponent

            class NoInit(LibraryComponent):
                @keyword
                def my_keyword(self):
                    pass
        """))
        errors = validate_plugin_class(plugin)
        assert len(errors) == 1
        assert "__init__" in errors[0]

    def test_missing_keyword_decorator(self, tmp_path: Path):
        plugin = tmp_path / "NoKeyword.py"
        plugin.write_text(textwrap.dedent("""\
            from Browser.base.librarycomponent import LibraryComponent

            class NoKeyword(LibraryComponent):
                def __init__(self, library):
                    super().__init__(library)

                def not_a_keyword(self):
                    pass
        """))
        errors = validate_plugin_class(plugin)
        assert len(errors) == 1
        assert "@keyword" in errors[0]

    def test_syntax_error(self, tmp_path: Path):
        plugin = tmp_path / "Broken.py"
        plugin.write_text("def broken(:\n    pass\n")
        errors = validate_plugin_class(plugin)
        assert len(errors) == 1
        assert "Syntax error" in errors[0]

    def test_wrong_init_param_name(self, tmp_path: Path):
        plugin = tmp_path / "WrongParam.py"
        plugin.write_text(textwrap.dedent("""\
            from robot.api.deco import keyword
            from Browser.base.librarycomponent import LibraryComponent

            class WrongParam(LibraryComponent):
                def __init__(self, lib):
                    super().__init__(lib)

                @keyword
                def my_keyword(self):
                    pass
        """))
        errors = validate_plugin_class(plugin)
        assert len(errors) == 1
        assert "library" in errors[0]


class TestValidateJsExtension:
    """Tests for validate_js_extension()."""

    def test_valid_js_extension(self, tmp_path: Path):
        js_file = tmp_path / "extension.js"
        js_file.write_text(textwrap.dedent("""\
            async function myKeyword(selector, logger, page) {
                return "hello";
            }
            exports.__esModule = true;
            exports.myKeyword = myKeyword;
        """))
        errors = validate_js_extension(js_file)
        assert errors == []

    def test_missing_file(self, tmp_path: Path):
        errors = validate_js_extension(tmp_path / "missing.js")
        assert len(errors) == 1
        assert "not found" in errors[0]

    def test_missing_esmodule_flag(self, tmp_path: Path):
        js_file = tmp_path / "no_esmodule.js"
        js_file.write_text(textwrap.dedent("""\
            async function myKeyword() { return "hello"; }
            exports.myKeyword = myKeyword;
        """))
        errors = validate_js_extension(js_file)
        assert len(errors) == 1
        assert "__esModule" in errors[0]

    def test_no_exports(self, tmp_path: Path):
        js_file = tmp_path / "no_exports.js"
        js_file.write_text(textwrap.dedent("""\
            exports.__esModule = true;
        """))
        errors = validate_js_extension(js_file)
        assert len(errors) == 1
        assert "No function exports" in errors[0]

    def test_es_module_syntax_detected(self, tmp_path: Path):
        js_file = tmp_path / "es_module.js"
        js_file.write_text(textwrap.dedent("""\
            import something from 'somewhere';
            export const myKeyword = async () => "hello";
        """))
        errors = validate_js_extension(js_file)
        assert any("ES module" in e for e in errors)


class TestLoadConfig:
    """Tests for load_plugin_config()."""

    def test_load_default_config(self):
        config = load_plugin_config(
            Path(__file__).parent.parent / "config" / "plugin_config.yaml"
        )
        assert "scaffolding" in config
        assert "validation" in config
        assert "documentation" in config

    def test_missing_config(self, tmp_path: Path):
        with pytest.raises(FileNotFoundError):
            load_plugin_config(tmp_path / "nonexistent.yaml")

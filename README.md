# Browser Library Plugin Development

> Create custom Python plugins to extend the Robot Framework Browser library with new keywords and capabilities.

## Overview

### What is this?

A developer toolkit for building plugins that extend the [robotframework-browser](https://github.com/MarketSquare/robotframework-browser) library. It provides scaffolding scripts, validation tools, working examples, and a JavaScript extension template so you can add custom Robot Framework keywords that interact with Playwright-powered browsers.

### Why use this?

The built-in Browser library covers most browser automation needs, but some testing scenarios require custom keywords that combine multiple operations, access Playwright features not yet exposed as keywords, or integrate with external systems. Without plugins, you'd need to fork the Browser library or build a separate library from scratch. The plugin API lets you extend the library cleanly while keeping access to its full internal API (gRPC channel, assertion engine, existing keywords).

### When to use this?

Use this workflow when:

- The built-in Browser library keywords are insufficient for your testing needs
- You need to combine multiple Browser operations into a single keyword
- You want direct access to Playwright page-level APIs from Python
- You need to integrate browser testing with external systems or custom JavaScript

**Example use cases:**

- Adding a `Mouse Wheel` keyword that calls Playwright's `page.mouse.wheel()` directly
- Creating a `Get Page Metadata` keyword that extracts title, URL, charset, and viewport in one call
- Building a plugin that integrates with a custom authentication service during browser tests
- Wrapping complex multi-step workflows (login, navigate, verify) into single domain-specific keywords

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Robot Framework Browser library installed and initialized

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-marketsquare-robotframework-browser-plugin-development.git
cd workflow-marketsquare-robotframework-browser-plugin-development
pip install -r requirements.txt
rfbrowser init  # Initialize Browser library Node.js dependencies
```

### Basic Usage

**Generate a new plugin:**

```bash
python scripts/create_plugin.py MyPlugin --with-js-extension
```

**Validate a plugin:**

```bash
python scripts/validate_plugin.py src/plugins/example_plugin.py --js src/js_extensions/example_extension.js
```

**Use the example plugin in a Robot Framework test:**

```robotframework
*** Settings ***
Library    Browser    plugins=${CURDIR}/src/plugins/example_plugin.py

*** Test Cases ***
Example Plugin Test
    New Browser    chromium    headless=true
    New Context
    New Page       https://example.com
    ${loc}=        Get Location Object
    Should Contain    ${loc.hostname}    example.com
```

---

## Project Structure

```
workflow-marketsquare-robotframework-browser-plugin-development/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── plugin_config.yaml          # Default settings for scaffolding and validation
├── src/
│   ├── __init__.py
│   ├── plugins/
│   │   ├── __init__.py
│   │   └── example_plugin.py       # Full working plugin example
│   ├── js_extensions/
│   │   └── example_extension.js    # JavaScript extension for Playwright access
│   └── utils/
│       ├── __init__.py
│       └── plugin_helpers.py       # Validation and config utilities
├── scripts/
│   ├── create_plugin.py            # Plugin scaffolding generator
│   ├── validate_plugin.py          # Plugin structure validator
│   └── generate_docs.py            # Keyword documentation generator
└── tests/
    ├── __init__.py
    ├── test_plugin_structure.py     # Unit tests for validation utilities
    └── example_tests.robot          # Robot Framework integration tests
```

**Why this structure?** Plugins for the Browser library span two languages (Python and JavaScript) and two concerns (keyword implementation and testing). The `src/plugins/` and `src/js_extensions/` directories separate these cleanly. The `scripts/` directory provides developer-facing CLI tools for the create-validate-document lifecycle. The `config/` directory centralizes settings that control scaffolding defaults and validation rules.

---

## Configuration

The `config/plugin_config.yaml` file controls scaffolding and validation behavior.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `scaffolding.include_js_extension` | Whether `create_plugin.py` generates a JS extension stub | `false` |
| `scaffolding.include_test_suite` | Whether to generate a Robot Framework test stub | `true` |
| `validation.check_inheritance` | Verify plugin class inherits from LibraryComponent | `true` |
| `validation.check_keyword_decorators` | Verify methods use the `@keyword` decorator | `true` |
| `validation.check_init_signature` | Verify `__init__` accepts `library` parameter | `true` |
| `validation.check_js_commonjs` | Verify JS extensions use CommonJS exports | `true` |
| `documentation.output_dir` | Where generated HTML docs are written | `docs` |
| `documentation.format` | Output format for libdoc | `html` |

---

## Detailed Usage

### Step-by-Step Plugin Development Guide

#### Step 1: Create a Plugin Class

Every plugin must inherit from `LibraryComponent` and accept a `library` parameter:

```python
from Browser import Browser
from Browser.base.librarycomponent import LibraryComponent

class MyPlugin(LibraryComponent):
    def __init__(self, library: Browser) -> None:
        super().__init__(library)
```

This gives your plugin access to:
- `self.library` — the full Browser library instance (call any keyword)
- `self.playwright` — the Playwright gRPC wrapper
- `self.timeout`, `self.strict_mode` — current library settings
- `self.resolve_selector()` — selector prefix resolution
- `self.initialize_js_extension()` — register JS keyword modules

#### Step 2: Implement Keywords

Decorate methods with `@keyword` to expose them to Robot Framework:

```python
from robot.api.deco import keyword

class MyPlugin(LibraryComponent):
    # ...

    @keyword(tags=("Plugin",))
    def get_page_title_uppercase(self) -> str:
        """Return the page title in uppercase."""
        title = self.library.get_title()
        return title.upper()
```

Three patterns for implementing keywords:

1. **Call existing keywords** via `self.library.<keyword_name>()`
2. **Direct gRPC** via `self.playwright.grpc_channel()` for low-level Playwright access
3. **JavaScript extensions** via `self.call_js_keyword()` for page-level JS execution

#### Step 3: Add a JavaScript Extension (Optional)

Create a CommonJS module with async functions:

```javascript
async function scrollToBottom(logger, page) {
    logger("Scrolling to bottom");
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    return await page.evaluate("document.scrollingElement.scrollTop");
}

exports.__esModule = true;
exports.scrollToBottom = scrollToBottom;
```

Register it in your plugin's `__init__`:

```python
def __init__(self, library: Browser) -> None:
    super().__init__(library)
    self.initialize_js_extension(Path(__file__).parent / "my_extension.js")
```

Call it from a keyword:

```python
@keyword
def scroll_to_bottom(self) -> int:
    return self.call_js_keyword("scrollToBottom")
```

**Reserved parameter names** (`page`, `logger`, `context`, `browser`, `playwright`) are auto-injected by the Browser library at runtime — do not pass them manually.

#### Step 4: Import in a Test Suite

```robotframework
*** Settings ***
Library    Browser    plugins=${CURDIR}/MyPlugin.py

# Multiple plugins:
# Library    Browser    plugins=${CURDIR}/PluginA.py,${CURDIR}/PluginB.py

# Plugin with arguments:
# Library    Browser    plugins=${CURDIR}/MyPlugin.py;arg1;arg2
```

#### Step 5: Generate Documentation

```bash
python scripts/generate_docs.py src/plugins/example_plugin.py --output docs/Browser.html
```

Or directly with libdoc:

```bash
python -m robot.libdoc "Browser::plugins=src/plugins/example_plugin.py" docs/Browser.html
```

Plugin keywords appear alongside built-in keywords and are tagged with `Plugin` for filtering.

### Scaffolding Script Options

```bash
python scripts/create_plugin.py --help

# Create a basic plugin
python scripts/create_plugin.py MyPlugin

# Create with JS extension
python scripts/create_plugin.py MyPlugin --with-js-extension

# Custom output directory
python scripts/create_plugin.py MyPlugin --output-dir ./custom/path

# Custom description
python scripts/create_plugin.py MyPlugin --description "Handles OAuth login flows"
```

### Validation Script Options

```bash
python scripts/validate_plugin.py --help

# Validate Python plugin only
python scripts/validate_plugin.py src/plugins/example_plugin.py

# Validate Python plugin + JS extension
python scripts/validate_plugin.py src/plugins/example_plugin.py \
    --js src/js_extensions/example_extension.js
```

---

## Development

### Running Tests

```bash
# Unit tests (no browser required)
pytest tests/test_plugin_structure.py -v

# Robot Framework integration tests (requires rfbrowser init)
robot tests/example_tests.robot
```

### Code Style

Python code follows standard Robot Framework conventions. Use `ruff` for formatting:

```bash
pip install ruff
ruff check src/ scripts/ tests/
ruff format src/ scripts/ tests/
```

---

## References

- [Browser Library Plugin API Documentation](https://github.com/MarketSquare/robotframework-browser/blob/main/docs/plugins/README.md)
- [Browser Library Keyword Documentation](https://marketsquare.github.io/robotframework-browser/Browser.html)
- [Robot Framework Browser Repository](https://github.com/MarketSquare/robotframework-browser)
- [Robot Framework Dynamic Library API](https://robotframework.org/robotframework/latest/RobotFrameworkUserGuide.html#dynamic-library-api)
- [PythonLibCore (Plugin infrastructure)](https://github.com/robotframework/PythonLibCore)

---

## License

Apache License 2.0

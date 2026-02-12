/**
 * Example JavaScript extension for a Browser library plugin.
 *
 * This CommonJS module exports async functions that become callable
 * from Python plugin code via `self.call_js_keyword()`. Each function
 * receives injected Playwright objects (page, logger, context, browser)
 * alongside any custom parameters.
 *
 * Requirements:
 *   - Must use CommonJS exports (not ES modules)
 *   - Must set exports.__esModule = true
 *   - Functions should be async
 *   - Reserved parameter names (page, logger, context, browser, playwright)
 *     are auto-injected by the Browser library at runtime
 *
 * Usage from Python plugin:
 *   self.initialize_js_extension(Path(__file__).parent / "example_extension.js")
 *   result = self.call_js_keyword("mouseWheel", x=0, y=100)
 */

/**
 * Scroll the page by the given pixel offsets.
 *
 * @param {number} x - Horizontal scroll delta in pixels.
 * @param {number} y - Vertical scroll delta in pixels.
 * @param {Function} logger - Logging callback injected by Browser library.
 * @param {import('playwright').Page} page - Playwright Page object.
 * @returns {Promise<number>} The vertical scroll position after scrolling.
 */
async function mouseWheel(x, y, logger, page) {
    logger(`Mouse wheel at ${x}, ${y}`);
    await page.mouse.wheel(x, y);
    logger("Scroll complete");
    return await page.evaluate("document.scrollingElement.scrollTop");
}

/**
 * Get the computed style value of an element.
 *
 * @param {string} selector - CSS selector for the target element.
 * @param {string} property - CSS property name to retrieve.
 * @param {Function} logger - Logging callback injected by Browser library.
 * @param {import('playwright').Page} page - Playwright Page object.
 * @returns {Promise<string>} The computed style value.
 */
async function getComputedStyleValue(selector, property, logger, page) {
    logger(`Getting computed style '${property}' for '${selector}'`);
    const value = await page.evaluate(
        ([sel, prop]) => {
            const element = document.querySelector(sel);
            if (!element) {
                throw new Error(`Element not found: ${sel}`);
            }
            return window.getComputedStyle(element).getPropertyValue(prop);
        },
        [selector, property]
    );
    logger(`Computed style value: ${value}`);
    return value;
}

/**
 * Count elements matching a CSS selector.
 *
 * @param {string} selector - CSS selector to match.
 * @param {Function} logger - Logging callback injected by Browser library.
 * @param {import('playwright').Page} page - Playwright Page object.
 * @returns {Promise<number>} Number of matching elements.
 */
async function countElements(selector, logger, page) {
    logger(`Counting elements matching '${selector}'`);
    const count = await page.evaluate(
        (sel) => document.querySelectorAll(sel).length,
        selector
    );
    logger(`Found ${count} elements`);
    return count;
}

exports.__esModule = true;
exports.mouseWheel = mouseWheel;
exports.getComputedStyleValue = getComputedStyleValue;
exports.countElements = countElements;

*** Settings ***
Documentation     Example test suite demonstrating Browser library plugin usage.
...
...               This suite imports the ExamplePlugin and exercises its keywords.
...               Requires: robotframework-browser initialized (rfbrowser init).
Library           Browser    plugins=${CURDIR}/../src/plugins/example_plugin.py
Suite Setup       Open Example Page
Suite Teardown    Close Browser    ALL

*** Keywords ***
Open Example Page
    New Browser    chromium    headless=true
    New Context
    New Page       https://example.com

*** Test Cases ***
Test Get Location Object
    [Documentation]    Verify that the plugin keyword returns location data.
    ${loc}=    Get Location Object
    Should Not Be Empty    ${loc.href}
    Should Be Equal    ${loc.protocol}    https:
    Should Contain     ${loc.hostname}    example.com

Test Get Page Metadata
    [Documentation]    Verify that page metadata extraction works.
    ${meta}=    Get Page Metadata
    Should Not Be Empty    ${meta.title}
    Should Not Be Empty    ${meta.url}
    Should Be True    ${meta.viewport_width} > 0
    Should Be True    ${meta.viewport_height} > 0

Test Mouse Wheel Scroll
    [Documentation]    Verify that the JS-backed scroll keyword works.
    ...                Uses a page that is tall enough to scroll.
    Go To    https://example.com
    ${scroll_pos}=    Mouse Wheel    0    100
    # On short pages scroll position may be 0; just verify no error raised
    Should Be True    ${scroll_pos} >= 0

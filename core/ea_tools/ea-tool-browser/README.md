# Browser

Controls the embedded Chromium browser inside Encre Agent Desktop to browse the web, interact with pages, and extract information.

## What it does

A single `browser` tool wrapping `EncreBrowserSession` inside the Desktop webview, driven through the Chrome DevTools Protocol (CDP) via a WebSocket relay. It offers a large action set: `navigate`, `click`/`click_at`/`double_click_at`/`right_click_at`, `type`/`type_at`, `screenshot`/`screenshot_viewport`, `get_html`/`get_text`/`get_all_text`, `execute_js`, `wait_for_selector`/`wait`, `scroll_to`, `fill_form`, `press_key`/`hotkey`, `hover`/`hover_at`, `drag`, `get_viewport`, `get_state`, `save_cookies`/`load_cookies`, `close_session`, `a11y_snapshot`, `click_by_role`, `click_text`, `find_text`, `get_by_text_count`, `get_page_structure`, `select_option`, `get_attribute`/`get_property`, tab management, dialog/file-chooser handlers, `execute_cdp`, and `agent_control`.

## How to use

1. `navigate(url)` loads a page; a plain query is routed to the user's configured search engine.
2. `get_page_structure()` maps every interactive element with tag, role, visible text, and bounding box.
3. Prefer text/role matching (`click_text`, `click_by_role`); use `find_text` / `get_by_text_count` to disambiguate.
4. Fill fields with `type`/`fill_form`/`select_option`, or act on coordinates from `screenshot()`.
5. Extract with `get_all_text`/`get_text`/`get_html`/`get_attribute`/`execute_js`.

**Tips:** call `get_page_structure()` after every navigation — text/role matching survives page changes, coordinates do not. Install `set_dialog_handler`/`set_file_chooser_handler` before triggering dialogs. Never ask the user for passwords or credentials in chat.

## Configuration

None required.

## Requirements

Bundled with Encre Agent Desktop; no extra setup.

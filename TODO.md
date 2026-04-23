# TODO: Fix selenium_ui_tests.py failing tests

## Plan
1. [x] Fix `flask_server` fixture: Use `werkzeug.serving.make_server` + health-check poll + shutdown.
2. [x] Fix `test_login_valid` email bug: Store `time.time()` in a variable.
3. [x] Replace `time.sleep()` waits with `WebDriverWait` conditions.
4. [x] Normalize assertions to use `.text` instead of `get_attribute("innerHTML")`.
5. [x] Modernize Chrome options (`--headless`, `--disable-gpu`).
6. [x] Run tests to verify.
7. [x] Attempt completion.


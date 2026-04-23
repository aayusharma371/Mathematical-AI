import pytest
import time
import threading
import urllib.request
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from app import app

@pytest.fixture(scope="function")
def flask_server():
    """Start live Flask server for Selenium."""
    from auth import clear_users
    clear_users()
    app.testing = False
    from werkzeug.serving import make_server
    server = make_server("127.0.0.1", 5000, app)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    # Poll until the server is ready
    for _ in range(30):
        try:
            with urllib.request.urlopen("http://127.0.0.1:5000/", timeout=1) as resp:
                if resp.status == 200:
                    break
        except Exception:
            time.sleep(0.5)
    yield
    server.shutdown()

@pytest.fixture(scope="function")
def driver(flask_server):
    """Chrome driver with manager."""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.implicitly_wait(5)
    yield driver
    driver.quit()

class TestAuthUI:
    def test_register_missing_fields(self, driver):
        driver.get("http://localhost:5000/register.html")
        driver.find_element(By.ID, "password").send_keys("test")
        driver.find_element(By.ID, "mobile").send_keys("123")
        driver.find_element(By.TAG_NAME, "button").click()
        results_div = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.ID, "results"))
        )
        assert results_div.is_displayed()
        error_div = results_div.find_element(By.CSS_SELECTOR, ".error")
        assert "All fields required" in error_div.text

    def test_register_invalid_email(self, driver):
        driver.get("http://localhost:5000/register.html")
        driver.find_element(By.ID, "email").send_keys("invalid")
        driver.find_element(By.ID, "password").send_keys("Test12!")
        driver.find_element(By.ID, "mobile").send_keys("1234567890")
        driver.find_element(By.TAG_NAME, "button").click()
        results_div = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.ID, "results"))
        )
        error_div = results_div.find_element(By.CSS_SELECTOR, ".error")
        assert "Invalid email format" in error_div.text

    def test_register_short_password(self, driver):
        driver.get("http://localhost:5000/register.html")
        driver.find_element(By.ID, "email").send_keys("test@ex.com")
        driver.find_element(By.ID, "password").send_keys("short")
        driver.find_element(By.ID, "mobile").send_keys("1234567890")
        driver.find_element(By.TAG_NAME, "button").click()
        error_div = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".error"))
        )
        assert "Password too short (min 8)" in error_div.text

    def test_register_valid(self, driver):
        driver.get("http://localhost:5000/register.html")
        driver.find_element(By.ID, "email").send_keys("selenium-" + str(time.time()) + "@test.com")
        driver.find_element(By.ID, "password").send_keys("Secure12!ab")
        driver.find_element(By.ID, "mobile").send_keys("9876543210")
        driver.find_element(By.TAG_NAME, "button").click()
        success_div = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".success"))
        )
        assert "User registered successfully" in success_div.text

class TestLoginUI:
    def test_login_missing(self, driver):
        driver.get("http://localhost:5000/login.html")
        driver.find_element(By.ID, "password").send_keys("test")
        driver.find_element(By.TAG_NAME, "button").click()
        error_div = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".error"))
        )
        assert "Email and password required" in error_div.text

    def test_login_valid(self, driver):
        email = "loginvalid-" + str(time.time()) + "@test.com"
        # First register
        driver.get("http://localhost:5000/register.html")
        driver.find_element(By.ID, "email").send_keys(email)
        driver.find_element(By.ID, "password").send_keys("Valid12!ab")
        driver.find_element(By.ID, "mobile").send_keys("1234567890")
        driver.find_element(By.TAG_NAME, "button").click()
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".success"))
        )
        # Then login
        driver.get("http://localhost:5000/login.html")
        driver.find_element(By.ID, "email").send_keys(email)
        driver.find_element(By.ID, "password").send_keys("Valid12!ab")
        driver.find_element(By.TAG_NAME, "button").click()
        success_div = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".success"))
        )
        assert "Login successful" in success_div.text

class TestCoreUI:
    def test_solve_valid_expression(self, driver):
        driver.get("http://localhost:5000/")
        driver.find_element(By.ID, "question").send_keys("what is 5 plus 3")
        driver.find_element(By.TAG_NAME, "button").click()
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.ID, "results"))
        )
        result_div = driver.find_element(By.ID, "answer-value")
        assert "8" in result_div.text

    def test_solve_empty(self, driver):
        driver.get("http://localhost:5000/")
        driver.find_element(By.TAG_NAME, "button").click()
        alert = WebDriverWait(driver, 5).until(EC.alert_is_present())
        alert_text = alert.text
        alert.accept()
        assert "enter a math problem" in alert_text.lower()

if __name__ == "__main__":
    pytest.main(["selenium_ui_tests.py", "--html=selenium_report.html", "--self-contained-html"])


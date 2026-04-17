import pytest
import time
import threading
import subprocess
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from app import app  # For testing mode

@pytest.fixture(scope="session")
def flask_server():
    """Start Flask server in background thread."""
    app.testing = False  # Live mode
    server_thread = threading.Thread(target=lambda: app.run(port=5000, debug=False), daemon=True)
    server_thread.start()
    time.sleep(3)  # Wait startup
    yield
    # No stop needed for daemon

@pytest.fixture(scope="function")
def driver(flask_server):
    """Chrome driver with manager."""
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Optional: remove for visible
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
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
        wait = WebDriverWait(driver, 5)
        error_div = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".error")))
        assert "All fields required" in error_div.text

    def test_register_invalid_email(self, driver):
        driver.get("http://localhost:5000/register.html")
        driver.find_element(By.ID, "email").send_keys("invalid")
        driver.find_element(By.ID, "password").send_keys("Test12!")
        driver.find_element(By.ID, "mobile").send_keys("1234567890")
        driver.find_element(By.TAG_NAME, "button").click()
        error_div = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".error")))
        assert "Invalid email" in error_div.text

    def test_register_short_password(self, driver):
        driver.get("http://localhost:5000/register.html")
        driver.find_element(By.ID, "email").send_keys("test@ex.com")
        driver.find_element(By.ID, "password").send_keys("short")
        driver.find_element(By.ID, "mobile").send_keys("1234567890")
        driver.find_element(By.TAG_NAME, "button").click()
        error_div = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".error")))
        assert "Password too short" in error_div.text

    def test_register_valid(self, driver):
        driver.get("http://localhost:5000/register.html")
        driver.find_element(By.ID, "email").send_keys("selenium@test.com")
        driver.find_element(By.ID, "password").send_keys("Secure12!ab")
        driver.find_element(By.ID, "mobile").send_keys("9876543210")
        driver.find_element(By.TAG_NAME, "button").click()
        success_div = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".success")))
        assert "registered successfully" in success_div.text.lower()

class TestLoginUI:
    def test_login_missing(self, driver):
        driver.get("http://localhost:5000/login.html")
        driver.find_element(By.ID, "password").send_keys("test")
        driver.find_element(By.TAG_NAME, "button").click()
        error_div = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".error")))
        assert "required" in error_div.text.lower()

    def test_login_valid(self, driver):
        # First register
        driver.get("http://localhost:5000/register.html")
        driver.find_element(By.ID, "email").send_keys("loginvalid@test.com")
        driver.find_element(By.ID, "password").send_keys("Valid12!ab")
        driver.find_element(By.ID, "mobile").send_keys("1234567890")
        driver.find_element(By.TAG_NAME, "button").click()
        WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".success")))
        # Then login
        driver.get("http://localhost:5000/login.html")
        driver.find_element(By.ID, "email").send_keys("loginvalid@test.com")
        driver.find_element(By.ID, "password").send_keys("Valid12!ab")
        driver.find_element(By.TAG_NAME, "button").click()
        success_div = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".success")))
        assert "Login successful" in success_div.text

class TestCoreUI:
    def test_solve_valid_expression(self, driver):
        driver.get("http://localhost:5000/")
        driver.find_element(By.ID, "question").send_keys("what is 5 plus 3")
        driver.find_element(By.TAG_NAME, "button").click()
        # Wait results show
        time.sleep(3)
        result_div = driver.find_element(By.ID, "answer-value")
        assert "8" in result_div.text

    def test_solve_empty(self, driver):
        driver.get("http://localhost:5000/")
        driver.find_element(By.TAG_NAME, "button").click()
        alert_text = driver.switch_to.alert.text
        driver.switch_to.alert.accept()
        assert "enter a math problem" in alert_text.lower()

if __name__ == "__main__":
    pytest.main(["selenium_ui_tests.py", "--html=selenium_report.html", "--self-contained-html"])


import pytest
import time
import threading
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
# Note: Run with server at localhost:5000

@pytest.fixture(scope="function")
def driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.implicitly_wait(5)
    yield driver
    driver.quit()

# Auth Register Tests
def test_register_invalid_email(driver):
    driver.get("http://localhost:5000/register.html")
    driver.find_element(By.ID, "email").send_keys("invalid")
    driver.find_element(By.ID, "password").send_keys("Test12!")
    driver.find_element(By.ID, "mobile").send_keys("1234567890")
    driver.find_element(By.TAG_NAME, "button").click()
    error_div = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".error")))
    assert "Invalid email" in error_div.text

def test_register_short_password(driver):
    driver.get("http://localhost:5000/register.html")
    driver.find_element(By.ID, "email").send_keys("test@example.com")
    driver.find_element(By.ID, "password").send_keys("short")
    driver.find_element(By.ID, "mobile").send_keys("1234567890")
    driver.find_element(By.TAG_NAME, "button").click()
    error_div = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".error")))
    assert "Password too short" in error_div.text

def test_register_valid(driver):
    driver.get("http://localhost:5000/register.html")
    driver.find_element(By.ID, "email").send_keys("ui_test@example.com")
    driver.find_element(By.ID, "password").send_keys("Secure12!ab")
    driver.find_element(By.ID, "mobile").send_keys("9876543210")
    driver.find_element(By.TAG_NAME, "button").click()
    success_div = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".success")))
    assert "registered" in success_div.text.lower()

# Login Tests
def test_login_valid(driver):
    # Pre-register if needed
    driver.get("http://localhost:5000/register.html")
    driver.find_element(By.ID, "email").send_keys("login_ui@test.com")
    driver.find_element(By.ID, "password").send_keys("Valid12!ab")
    driver.find_element(By.ID, "mobile").send_keys("1234567890")
    driver.find_element(By.TAG_NAME, "button").click()
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".success")))
    
    driver.get("http://localhost:5000/login.html")
    driver.find_element(By.ID, "email").send_keys("login_ui@test.com")
    driver.find_element(By.ID, "password").send_keys("Valid12!ab")
    driver.find_element(By.TAG_NAME, "button").click()
    success_div = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".success")))
    assert "Login successful" in success_div.text

# Core Solve Tests
def test_solve_expression(driver):
    driver.get("http://localhost:5000/")
    driver.find_element(By.ID, "question").send_keys("what is 5 plus 3")
    driver.find_element(By.TAG_NAME, "button").click()
    time.sleep(3)  # Wait JS
    result_div = driver.find_element(By.ID, "answer-value")
    assert "8" in result_div.text

def test_solve_invalid(driver):
    driver.get("http://localhost:5000/")
    driver.find_element(By.ID, "question").send_keys("invalid^^")
    driver.find_element(By.TAG_NAME, "button").click()
    time.sleep(3)
    error_div = driver.find_element(By.ID, "error-result")
    assert error_div.is_displayed()

print("Selenium UI tests ready. Run: pytest output/selenium_ui_tests.py --html=selenium_report.html")


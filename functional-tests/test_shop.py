import uuid

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait


def wait_message(browser, text):
    WebDriverWait(browser, 15).until(
        lambda d: text in d.find_element(By.ID, "message").text)


def register(browser, email=None):
    name = "Test " + uuid.uuid4().hex[:8]
    browser.find_element(By.ID, "name").send_keys(name)
    browser.find_element(By.ID, "email").send_keys(email or uuid.uuid4().hex + "@example.com")
    browser.find_element(By.ID, "add-user").click()
    return name


def order(browser, product, quantity):
    Select(browser.find_element(By.ID, "product")).select_by_visible_text(product)
    box = browser.find_element(By.ID, "quantity")
    box.clear()
    box.send_keys(str(quantity))
    browser.find_element(By.ID, "place-order").click()


def test_home_page_lists_products(browser):
    assert browser.title == "ShopOps"
    assert "Mechanical Keyboard" in browser.find_element(By.ID, "products").text


def test_register_customer(browser):
    name = register(browser)
    wait_message(browser, "Registered " + name)


def test_duplicate_email_shows_error(browser):
    email = uuid.uuid4().hex + "@example.com"
    wait_message(browser, "Registered " + register(browser, email))
    browser.find_element(By.ID, "name").clear()
    register(browser, email)
    wait_message(browser, "email already registered")


def test_complete_order_workflow(browser):
    name = register(browser)
    wait_message(browser, "Registered " + name)
    order(browser, "Wireless Mouse", 2)
    wait_message(browser, "placed: Rs 5000")
    first = browser.find_element(By.CSS_SELECTOR, "#orders tr").text
    assert name in first and "Wireless Mouse" in first


def test_out_of_stock_shows_error(browser):
    wait_message(browser, "Registered " + register(browser))
    order(browser, "Limited Edition Webcam", 1)
    wait_message(browser, "not enough stock")

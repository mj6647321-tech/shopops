import os
import re

import pytest
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.getenv("BASE_URL", "http://frontend:5000")
REPORTS = os.getenv("REPORTS_DIR", "/reports")


@pytest.fixture
def browser():
    options = webdriver.ChromeOptions()
    for arg in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--window-size=1280,1000"):
        options.add_argument(arg)
    remote = os.getenv("SELENIUM_URL")
    driver = webdriver.Remote(remote, options=options) if remote else webdriver.Chrome(options=options)
    driver.get(BASE_URL)
    WebDriverWait(driver, 20).until(
        lambda d: d.execute_script("return document.body.dataset.ready") == "yes")
    yield driver
    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    driver = item.funcargs.get("browser")
    if report.when == "call" and report.failed and driver:
        folder = os.path.join(REPORTS, "screenshots")
        os.makedirs(folder, exist_ok=True)
        driver.save_screenshot(os.path.join(folder, re.sub(r"\W+", "_", item.name) + ".png"))

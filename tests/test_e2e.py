import pytest
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from automation.browser_service import close_driver, email, password
from services.bot_service import perform_search_logic, perform_purchase_logic

def get_adfree_driver():
    options = Options()
   
    options.add_argument("--host-resolver-rules=MAP pagead2.googlesyndication.com 127.0.0.1, MAP googleads.g.doubleclick.net 127.0.0.1")
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    return driver

def test_full_e2e_flow():
    driver_search = get_adfree_driver()
    try:
        products = perform_search_logic(driver_search, "Top", email, password)
        assert len(products) > 0, "No products found in search"
    finally:
        close_driver(driver_search)

    driver_purchase = get_adfree_driver()
    try:
        customer_data = {"name": "Test User", "address": "Test Address"}
      
        products_dict_list = [p.__dict__ for p in products]
        

        screenshot_path = perform_purchase_logic(driver_purchase, 0, products_dict_list, customer_data)
        

        assert os.path.exists(screenshot_path), "Checkout screenshot was not saved!"
        print(f"\nSuccess! Screenshot saved at: {screenshot_path}")
    finally:
        close_driver(driver_purchase)
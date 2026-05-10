import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.service import Service  
from selenium.webdriver.chrome.options import Options  
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os
from datetime import datetime
from domain.models import Product
from dotenv import load_dotenv
from functools import wraps

def retry_with_backoff(retries=3, backoff_in_seconds=2):

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            while True:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt >= retries:
                        logger.error(f"פעולת {func.__name__} נכשלה סופית לאחר {retries} ניסיונות. שגיאה: {e}")
                        raise
                    
                    sleep_time = backoff_in_seconds * (2 ** attempt)
                    logger.warning(f"שגיאה ב-{func.__name__} (ניסיון {attempt + 1}/{retries}). מנסה שוב בעוד {sleep_time} שניות...")
                    time.sleep(sleep_time)
                    attempt += 1
        return wrapper
    return decorator

load_dotenv() 
email = os.getenv("USER_EMAIL")
password = os.getenv("USER_PASSWORD")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_driver(headless=False):
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service

    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless")

    driver = webdriver.Chrome(options=chrome_options)
    return driver

def open_page_and_wait(driver, url, selector):
    start_time = time.time()
    try:
        logger.info(f"Navigating to {url}")
        driver.get(url)
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
        logger.info(f"Page loaded successfully. Took {time.time() - start_time:.2f}s")
    except TimeoutException:
        logger.error(f"Timeout loading {url}")
        raise
@retry_with_backoff(retries=3, backoff_in_seconds=2)
def search(driver, query):
    start_time = time.time()
    logger.info(f"Searching for: '{query}'")
    try:
        if "products" not in driver.current_url:
            logger.info("Navigating to products page...")
            driver.get("https://automationexercise.com/products")
        driver.save_screenshot("before_search.png")
        search_box = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "search_product"))
        )
        search_box.clear()
        search_box.send_keys(query)
        button = driver.find_element(By.ID, "submit_search")
        driver.execute_script("arguments[0].click();", button)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "single-products"))
        )
        
        
    except TimeoutException:
        driver.save_screenshot("debug_search.png")
        logger.error("Search elements not found")
        return []

    product_cards = driver.find_elements(By.CLASS_NAME, "single-products")
    res = []
    for index, card in enumerate(product_cards):
        try:
            name = card.find_element(By.TAG_NAME, "p").text
            raw_price = card.find_element(By.TAG_NAME, "h2").text
            image_src = card.find_element(By.TAG_NAME, "img").get_attribute("src")
            
     
            currency = raw_price[0] if raw_price else ""
            price_val = raw_price.replace(currency, "").strip() if raw_price else "0"
            
            try:
                product_url = card.find_element(By.XPATH, ".//ul/li/a").get_attribute("href")
            except NoSuchElementException:
                product_url = driver.current_url

            new_product=Product(name=name,price=price_val,img_src=image_src)
            new_product.id = str(index + 1)
            res.append(new_product)
            new_product.currency = currency                       
            new_product.product_url = product_url               
            new_product.source = "automationexercise.com"
        except Exception as e:
            continue

    logger.info(f"Found {len(res)} products in {time.time() - start_time:.2f}s")
    return res

def select_and_add_to_cart(driver, chosen_product):
    start_time = time.time() 
    try:
        close_btn = WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".close-modal")))
        close_btn.click()
       
        WebDriverWait(driver, 3).until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".modal")))
    except: pass

    buttons = WebDriverWait(driver, 10).until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".productinfo .add-to-cart")))
    if not buttons: raise Exception(f"No buttons found for: {chosen_product.name}")
    driver.execute_script("arguments[0].click();", buttons[0])

    try:
        continue_btn = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn-success.close-modal")))
        continue_btn.click()
        WebDriverWait(driver, 5).until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".modal"))) 
    except: pass
    logger.info(f"Added to cart in {time.time() - start_time:.2f}s")
    
@retry_with_backoff(retries=3, backoff_in_seconds=2)    
def run_checkout_flow(driver, customer_data):
    wait = WebDriverWait(driver, 20)
    
    try:

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        

        place_order_btn = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "a[href='/payment']")))
        driver.execute_script("arguments[0].click();", place_order_btn)
        
  
        wait.until(EC.presence_of_element_located((By.NAME, "name_on_card"))).send_keys(customer_data['name'])
        driver.find_element(By.NAME, "card_number").send_keys("4242424242424242")
        driver.find_element(By.NAME, "cvc").send_keys("311")
        driver.find_element(By.NAME, "expiry_month").send_keys("12")
        driver.find_element(By.NAME, "expiry_year").send_keys("2028")
        

        confirm_btn = driver.find_element(By.ID, "submit")
        driver.execute_script("arguments[0].click();", confirm_btn)

        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-qa='order-placed']")))
        
        screenshot_path = f"static/screenshots/success_{int(time.time())}.png"
        driver.save_screenshot(screenshot_path)
        return screenshot_path

    except Exception as e:
        driver.save_screenshot("debug_checkout_error.png") 
        raise e
    
def click_view_cart(driver):
    try:
        cart_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href='/view_cart']"))
        )
        
        
        cart_button.click()
        logger.info("Clicked on view cart button successfully")
        
    except Exception as e:
        logger.error(f"Could not click on view cart button: {e}")
        raise
    
@retry_with_backoff(retries=3, backoff_in_seconds=2)
def click_proceed_to_checkout(driver):
    try:
  
        checkout_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".check_out"))
        )
        checkout_button.click()
        logger.info("Clicked on Proceed To Checkout successfully")
        
    except Exception as e:
        logger.error(f"Could not click Proceed To Checkout: {e}")
        raise

def login_user(driver, email, password):
    try:
        
        driver.get("https://automationexercise.com/login")
        
       
        email_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[data-qa='login-email']"))
        )
        email_input.send_keys(email)
        
     
        driver.find_element(By.CSS_SELECTOR, "input[data-qa='login-password']").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button[data-qa='login-button']").click()
        
        logger.info("Logged in successfully")
        
    except Exception as e:
        logger.error(f"Could not login: {e}")
        raise
    
    
def close_driver(driver):
    if driver:
        driver.quit()
        logger.info("Driver closed")
        

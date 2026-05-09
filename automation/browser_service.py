import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.service import Service  # שונה מ-Edge
from selenium.webdriver.chrome.options import Options  # שונה מ-Edge
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os
from datetime import datetime
from domain.models import Product
from dotenv import load_dotenv

load_dotenv() 
email = os.getenv("USER_EMAIL")
password = os.getenv("USER_PASSWORD")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_driver(headless=True):
    chrome_options = Options()
    chrome_options.add_argument("--headless") # חובה בדוקר!
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
    chrome_options.add_argument("--window-size=1920,1080") # מסך מלא
    chrome_options.binary_location = "/usr/bin/google-chrome"
    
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
        driver.find_element(By.ID, "submit_search").click()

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
            
            # נרמול נתונים לפי דרישות סעיף 3.2
            currency = raw_price[0] if raw_price else ""
            price_val = raw_price.replace(currency, "").strip() if raw_price else "0"
            
            try:
                product_url = card.find_element(By.XPATH, ".//ul/li/a").get_attribute("href")
            except NoSuchElementException:
                product_url = driver.current_url

            new_product=Product(name=name,price=price_val,img_src=image_src)
            new_product.id = str(index + 1)
            res.append(new_product)
        except Exception as e:
            continue

    logger.info(f"Found {len(res)} products in {time.time() - start_time:.2f}s")
    return res

def select_and_add_to_cart(driver, chosen_product):
    """
    בוחר את המוצר הזול ביותר ומוסיף אותו לעגלה.
    """
    if not chosen_product:
        logger.error("No products to select from")
        return
    
    start_time = time.time()

    try:

        product_idx = int(chosen_product.id) - 1
        add_buttons = driver.find_elements(By.CSS_SELECTOR, ".add-to-cart")
        # לחיצה על הכפתור הראשון של המוצר שנבחר (בדרך כלל יש שניים ב-DOM)
        add_buttons[product_idx * 2].click()
        
        # המתנה לאישור שהתווסף לעגלה
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[text()='Continue Shopping']"))
        ).click()
        
        logger.info(f"Product added to cart. Took {time.time() - start_time:.2f}s")
    except Exception as e:
        logger.error(f"Failed to add to cart: {e}")
        raise
    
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

def click_proceed_to_checkout(driver):
    try:
        # איתור כפתור ה-Checkout בתוך העגלה לפי ה-Class שלו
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
        # ניווט ישיר לדף ההתחברות כדי לחסוך התעסקות עם חלוניות קופצות
        driver.get("https://automationexercise.com/login")
        
        # המתנה לשדה האימייל והזנת הנתונים
        email_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[data-qa='login-email']"))
        )
        email_input.send_keys(email)
        
        # הזנת סיסמה ולחיצה על כפתור ההתחברות
        driver.find_element(By.CSS_SELECTOR, "input[data-qa='login-password']").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button[data-qa='login-button']").click()
        
        logger.info("Logged in successfully")
        
    except Exception as e:
        logger.error(f"Could not login: {e}")
        raise
    
def run_checkout_flow(driver):
    try:
        logger.info("Looking for 'Place Order' button...")
        # 1. המתנה וגלילה לכפתור המעבר לתשלום
        btn = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "a[href='/payment']"))
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", btn)
        time.sleep(1) 
        
        # לחיצה דרך JS כדי לעקוף חסימות UI
        driver.execute_script("arguments[0].click();", btn)
        
        logger.info("Navigated to Payment page. Waiting for visibility...")
        
        # 2. וידוא מעבר דף והמתנה לשדה האשראי
        WebDriverWait(driver, 20).until(EC.url_contains("/payment"))
        name_field = WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((By.NAME, "name_on_card"))
        )
        
        # 3. מילוי פרטים (הורדנו את השורה הכפולה)
        name_field.send_keys("Tester Meir")
        driver.find_element(By.NAME, "card_number").send_keys("4242424242424242")
        driver.find_element(By.NAME, "cvc").send_keys("311")
        driver.find_element(By.NAME, "expiry_month").send_keys("12")
        driver.find_element(By.NAME, "expiry_year").send_keys("2028")
        
        # 4. לחיצה סופית וצילום מסך
        submit_btn = driver.find_element(By.ID, "submit")
        driver.execute_script("arguments[0].click();", submit_btn)
        
        logger.info("Order submitted! Waiting for success message...")
        time.sleep(3) 
        
        if not os.path.exists('static/screenshots'): os.makedirs('static/screenshots')
        path = f"static/screenshots/success_{int(time.time())}.png"
        driver.save_screenshot(path)
        
        return path
    except Exception as e:
        logger.error(f"Final checkout steps failed: {e}")
        raise
    
def close_driver(driver):
    if driver:
        driver.quit()
        logger.info("Driver closed")
        

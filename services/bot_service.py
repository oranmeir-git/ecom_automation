from automation.browser_service import search, select_and_add_to_cart, click_view_cart, click_proceed_to_checkout, login_user, run_checkout_flow
import logging
logger = logging.getLogger(__name__)

def cheapest_product(products):
    if not products: 
        return None
    try:
        # ניקוי כל תו שאינו מספר או נקודה עשרונית
        return min(products, key=lambda x: float(''.join(filter(lambda c: c.isdigit() or c == '.', str(x.price)))))
    except Exception as e:
        logger.error(f"Error parsing prices: {e}")
        return products[0] # Fallback למוצר הראשון אם החישוב נכשל


def search_and_buy(driver, query, email, password):
    logger.info(f"--- Starting new search for: {query} ---")
    
    products = search(driver, query)
    logger.info(f"Found {len(products)} products. Selecting cheapest...")
    
    cheapest = cheapest_product(products)
    if not cheapest:
        return products, None
    logger.info(f"Cheapest selected: {cheapest.name} - {cheapest.price}")

    select_and_add_to_cart(driver, cheapest)
    logger.info("Added to cart. Moving to checkout...")
    
    click_view_cart(driver)
    click_proceed_to_checkout(driver)
    logger.info("Proceeding to checkout...")
    
    
def search_and_buy(driver, query, email, password):
    logger.info(f"--- Starting new search for: {query} ---")
    
    login_user(driver, email, password)
    logger.info("Pre-login successful. Starting search...")
    
    products = search(driver, query)
    logger.info(f"Found {len(products)} products on page.")
    
    cheapest = cheapest_product(products)
    logger.info(f"Selected: {cheapest.name} (Price: {cheapest.price})")

    select_and_add_to_cart(driver,cheapest)
    logger.info("Product added to cart successfully.")
    
    click_view_cart(driver)
    click_proceed_to_checkout(driver)
    logger.info("Proceeding to checkout...")
    

    screenshot_path = run_checkout_flow(driver)
    logger.info(f"Flow completed! Screenshot saved at: {screenshot_path}")
   
    return products, screenshot_path



from automation.browser_service import search, select_and_add_to_cart, click_view_cart, click_proceed_to_checkout, login_user, run_checkout_flow
import logging

logger = logging.getLogger(__name__)

def cheapest_product(products, max_price=None):
    if not max_price: 
        return products
   
    return [p for p in products if float(''.join(filter(lambda c: c.isdigit() or c == '.', str(p.price)))) <= float(max_price)]

def perform_search_logic(driver, query, email, password, max_price=None):
    logger.info(f"--- Search started for: {query} ---")
    login_user(driver, email, password)
    products = search(driver, query)
    return products

def perform_purchase_logic(driver, selected_product_index, products, customer_data):
    from automation.browser_service import search, login_user
    from automation.browser_service import email, password

    product_dict = products[int(selected_product_index)]

    class ProductObject: pass
    p_obj = ProductObject()
    p_obj.id = "1"  
    p_obj.name = product_dict.get('name')
    p_obj.price = product_dict.get('price')
    p_obj.img_src = product_dict.get('img_src')


    login_user(driver, email, password)

  
    search(driver, p_obj.name)


    select_and_add_to_cart(driver, p_obj)
    click_view_cart(driver)
    click_proceed_to_checkout(driver)

    screenshot_path = run_checkout_flow(driver, customer_data)
    return screenshot_path



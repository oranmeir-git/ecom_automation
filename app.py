from flask import Flask, render_template, request, session
from automation.browser_service import get_driver, close_driver,email,password
from services.bot_service import perform_search_logic as search_products, perform_purchase_logic as complete_purchase
import uuid
import logging
from flask import g, has_request_context

app = Flask(__name__, template_folder='ui/templates')
app.secret_key = 'some_secret_key' 

class RequestIdFilter(logging.Filter):
    def filter(self, record):
        
        record.request_id = g.request_id if has_request_context() and hasattr(g, 'request_id') else 'System'
        return True


root_logger = logging.getLogger()
handler = logging.StreamHandler()
handler.addFilter(RequestIdFilter())
formatter = logging.Formatter('%(asctime)s - %(levelname)s - [ReqID: %(request_id)s] - %(message)s')
handler.setFormatter(formatter)
root_logger.handlers = [handler]
root_logger.setLevel(logging.INFO)

@app.before_request
def add_request_id():
   
    g.request_id = str(uuid.uuid4())[:8]

class UITraceHandler(logging.Handler):
    def emit(self, record):
        if has_request_context() and hasattr(g, 'trace_steps'):
            if record.levelno >= logging.INFO: 
                g.trace_steps.append(self.format(record))

ui_handler = UITraceHandler()
ui_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s', '%H:%M:%S'))
root_logger.addHandler(ui_handler)

@app.before_request
def setup_trace():
    g.trace_steps = []



@app.route("/")
def index():
    return render_template("dashboard.html")

@app.route("/search", methods=["POST"])
def search():
    query = request.form.get("search_term")
    max_p_input = request.form.get("max_price")
    

    if max_p_input:
        try:
            max_p = float(max_p_input)
            if max_p < 0: raise ValueError()
        except ValueError:
            return render_template("dashboard.html", status_messages=["שגיאה: הזן מחיר מקסימלי תקין וחיובי."])

    try:
        driver = get_driver(headless=False)
        all_products = search_products(driver, query, email, password)
    except Exception as e:
      
        return render_template("dashboard.html", status_messages=["אופס! משהו השתבש בחיפוש. ייתכן והאתר עמוס, נסה שוב."])
    finally:
        close_driver(driver)

    if not max_p_input:
        return render_template("dashboard.html", products=all_products)

    final_results = [p for p in all_products if "".join(filter(str.isdigit, str(p.price))) and float("".join(filter(str.isdigit, str(p.price)))) <= max_p]
    session['products'] = [p.__dict__ for p in final_results]
    return render_template("dashboard.html", products=final_results)

@app.route("/checkout_form", methods=["POST"])
def checkout_form():
    p_index = request.form.get("product_index")
    
    return render_template("dashboard.html", show_checkout_form=True, selected_index=p_index)

@app.route("/process_purchase", methods=["POST"])
def process_purchase():
    p_index = request.form.get("product_index")
    user_details = {"name": request.form.get("full_name"), "address": request.form.get("address")}
    products_from_session = session.get('products', [])
    
    driver = get_driver(headless=False)
    try:
        
        screenshot_path = complete_purchase(driver, p_index, products_from_session, user_details)
        
  
        return render_template("dashboard.html", screenshot=screenshot_path, trace_steps=g.trace_steps)
    finally:
        close_driver(driver)
        
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
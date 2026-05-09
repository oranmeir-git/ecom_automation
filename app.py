from flask import Flask, render_template, request
from automation.browser_service import (
    get_driver, close_driver,run_checkout_flow, email, password
)
from    services.bot_service import search_and_buy

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def dashboard():
    results = []
    screenshot_url = None
    if request.method == "POST":
        # שליפת המידע מה-Input לפי ה-name שהגדרת ב-HTML
        query = request.form.get("search_term")
        print(f"User wants to seek: {query}")
        
        # הפעלת הבוט עם המידע שהתקבל
        driver = get_driver(headless=False)
        try:
            
            results,screenshot_url = search_and_buy(driver, query, email, password)
            
        except Exception as e:
            print(f"Error during bot execution: {e}")
        finally:
            close_driver(driver)
            
        

    return render_template("dashboard.html", products=results, screenshot=screenshot_url)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
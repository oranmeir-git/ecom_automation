## 3. AI Errors and Solutions
During development, the AI suggested unstable recommendations that were fixed along the way:
* **The Error:** The AI suggested that to click on the cart button, the function should search for the word "cart" using `//a[contains(text(), 'cart')]`.
* **The Risk:** The word might change in the future or be written in capital letters. Since XPath is case-sensitive, the entire automation would break.
* **The Fix:** We changed the method to search for the link attribute `a[href='/view_cart']`, making the solution permanent and robust.

* **The Error:** The AI initially recommended writing the "cheapest product" selection logic inside the main Selenium automation script.    
**The Risk:** This creates "tight coupling," making it impossible to perform Unit Tests for the pricing logic without launching a full browser session. This violates the "Clean Architecture" requirement in the assignment.
**The Fix:**  I separated the logic into a standalone function in the Domain/Service layer. This function takes a list of objects and returns the cheapest one. This change allowed me to use pytest for fast, reliable unit testing as required in section 5 of the PDF.   

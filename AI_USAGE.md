# דוח שימוש בכלי AI - פרויקט אוטומציה

## 1. כלי AI שבהם נעשה שימוש 
* **Gemini 3 Flash (Google):** שימש להנחיה ארכיטקטונית, סקירת קוד (Code Review) ודיבאגינג של סלקטורים ב-Selenium.

## 2. פרומפטים נבחרים 
להלן דוגמאות לפרומפטים ששימשו במהלך הפיתוח:
1. "האם הפונקציה הזו בנויה טוב? [Code Snippet of click_view_cart]"
2. "אז מה שיש בפנים זה הדפדפן שלי כאילו אני מעביר לפונקציה את הדפדפן וכל התוכן שלו?"
3. "מה זה driver תזכיר לי שאני מקבל כמשתנה"
4. הסיבה לכך שמשתמשים ב  except,try היא כי אתה ממתין לתגובת השרת של האתר בשביל שלא יקרוס כל הקוד ?

## 3. AI Errors and Solutions
During development, the AI suggested unstable recommendations that were fixed along the way:
* **The Error:** The AI suggested that to click on the cart button, the function should search for the word "cart" using `//a[contains(text(), 'cart')]`.
* **The Risk:** The word might change in the future or be written in capital letters. Since XPath is case-sensitive, the entire automation would break.
* **The Fix:** We changed the method to search for the link attribute `a[href='/view_cart']`, making the solution permanent and robust.

* **The Error:** The AI initially recommended writing the "cheapest product" selection logic inside the main Selenium automation script.    
**The Risk:** This creates "tight coupling," making it impossible to perform Unit Tests for the pricing logic without launching a full browser session. This violates the "Clean Architecture" requirement in the assignment.
**The Fix:**  I separated the logic into a standalone function in the Domain/Service layer. This function takes a list of objects and returns the cheapest one. This change allowed me to use pytest for fast, reliable unit testing as required in section 5 of the PDF.   

## 4. מניעת דליפת סודות 
* **ללא Hardcoding:** פרטי הזדהות (אימייל וסיסמה) לא נכתבו מעולם ישירות בתוך קוד האוטומציה.
* **משתני סביבה:** כל הנתונים הרגישים נשמרים בקובץ `.env` שאינו מועלה ל-GitHub (מוגדר ב-`.gitignore`).
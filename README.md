# E-Commerce Automation App

אפליקציית Web מבוססת Flask שמפעילה אוטומציה מבוססת Selenium לביצוע תהליך מסחר שלם (End-to-End) באתר Automation Exercise. המערכת מאפשרת למשתמש לחפש מוצרים, לסנן אותם, ולשלוח בוט אוטומטי שמבצע את תהליך ההוספה לעגלה והצ'קאאוט.

## ארכיטקטורה והפרדת שכבות
הפרויקט בנוי בארכיטקטורה נקייה (Clean Architecture) עם הפרדה לשכבות הבאות:
* **Frontend (UI):** ממשק המשתמש (HTML/Jinja2) להזנת חיפושים והצגת סטטוס.
* **API / Endpoints (app.py):** הראוטרים של Flask שמקבלים את הבקשות ומפעילים את הלוגיקה.
* **Services (bot_service.py):** הלוגיקה העסקית שמנהלת את רצף הפעולות (חיפוש, רכישה).
* **Automation (browser_service.py):** קוד הסלניום שמבצע בפועל את הפעולות בדפדפן, כולל Waits, Retries וסלקטורים.
* **Domain (models.py):** הגדרת מבני הנתונים (כגון מודל `Product`).

## תכונות עמידות (Robustness) ואבחון (Observability)
* **Waits:** שימוש נרחב ב-`WebDriverWait` (Explicit Waits) במקום `time.sleep`.
* **Retries:** מנגנון Retry / Backoff לפעולות שבירות בדפדפן (כמו טעינת עמודים ולחיצות קריטיות).
* **Logging:** לוגים מובנים הכוללים זמני ריצה, שגיאות, ומזהה בקשה (`requestId`) לכל ריצה.
* **UI Trace:** הצגת מעקב (Trace) בסיסי בממשק המשתמש כדי לראות את התקדמות הבוט בזמן אמת.

## דרישות מקדימות
1. Python 3.10 ומעלה
2. דפדפן Google Chrome מותקן
3. מנהל התקן תואם ל-Chrome (מנוהל אוטומטית לרוב על ידי Selenium בגרסאות החדשות)

## התקנה והרצה

1. **שיבוט הפרויקט (Clone):**
   ```bash
   git clone <YOUR_GITHUB_REPO_LINK>
   cd ecom_automation
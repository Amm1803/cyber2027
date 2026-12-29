<div dir="rtl" align="right">

# איך מגישים

**הכלל:** תרגיל חדש = branch חדש = Pull Request חדש. והקבצים נמצאים **רק** בתיקייה של התרגיל.

בדוגמאות התלמיד הוא `student05` והתרגיל הוא `hw4`. החליפו לקוד ולתרגיל שלכם.

## פעם אחת בלבד

כדי שכתובת המייל שלכם לא תופיע במאגר:

1. ב-GitHub: **Settings**, ואז **Emails**, ומסמנים **Keep my email addresses private**. באותו דף מופיעה כתובת שמסתיימת ב-`users.noreply.github.com`.
2. במחשב, עם הכתובת הזו:

```bash
git config --global user.email "הכתובת-מ-GitHub"
git config --global user.name "student05"
```

אל תכתבו את השם שלכם בקבצים. הקוד `student05` מספיק.

## בכל תרגיל

**1. מתחילים מ-main מעודכן ופותחים branch חדש**

```bash
git switch main
git pull
git switch -c student05-hw4
```

**2. שמים את הקבצים במקום הנכון**

```
students/
  student05/
    hw4/
      hw4.txt          (כבר שם)
      solution.py
      answers.md
      graph.png
```

השם של קובץ הקוד הוא בדיוק `solution.py`. את התשובות כותבים ב-`answers.md`, ולא בקובץ Word.

**3. מריצים את הבדיקות במחשב**

```bash
pytest tests/hw4 --student student05
```

**4. בודקים מה עומד להישלח, ורק אז שולחים**

```bash
git add students/student05/hw4
git status
git commit -m "student05 hw4"
git push -u origin student05-hw4
```

ב-`git status`, תחת **Changes to be committed**, כל השורות צריכות להתחיל ב-`students/student05/hw4/`. אל תשתמשו ב-`git add .`, כי הוא מוסיף גם קבצים שלא קשורים לתרגיל.

**5. פותחים Pull Request**

נכנסים למאגר ב-GitHub, לוחצים **Compare & pull request**, ואז **Create pull request**. כעבור כדקה מופיעות בתחתית הדף הבדיקות:

| בדיקה | מה היא בודקת |
|---|---|
| Submission check | הקבצים במקום הנכון |
| HW4 tests | הקוד עובד |

שתיהן ירוקות? ההגשה התקבלה. אחת אדומה? מתקנים, ושולחים שוב `commit` ו-`push` לאותו branch. **לא** פותחים Pull Request נוסף.

## משהו השתבש?

| מה רואים | מה עושים |
|---|---|
| קובץ נמצא בתיקייה הראשית, או ישירות ב-`student05` | `git mv solution.py students/student05/hw4/solution.py` |
| העליתם `venv` או `.idea` | `git rm -r --cached students/student05/hw4/venv` |
| הבדיקה HW4 tests לא הופיעה בכלל | אין קבצים בתיקייה `hw4` שלכם. בדקו את המיקום. |
| שיניתם בטעות קובץ של המורה או של תלמיד אחר | `git checkout origin/main -- הנתיב-של-הקובץ` |
| ה-push נדחה כי אין הרשאה | כתבו למורה. |
| הכול התבלבל | ראו "מתחילים מחדש" |

אחרי כל תיקון: `git commit -m "fix"` ואז `git push`.

### מתחילים מחדש

1. מעתיקים את התיקייה `students/student05/hw4` למקום אחר במחשב, מחוץ למאגר.
2. פותחים branch נקי:

```bash
git fetch origin
git switch -c student05-hw4-new origin/main
```

3. מחזירים את התיקייה למקום, וממשיכים משלב 3.
4. סוגרים את ה-Pull Request הישן עם הכפתור **Close pull request**.

</div>

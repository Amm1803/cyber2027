<div dir="rtl" align="right">

# איך מגישים

**הכלל:** תרגיל חדש = branch חדש = Pull Request חדש. והקבצים נמצאים **רק** בתיקייה של התרגיל.

בדוגמאות התלמיד הוא `student05` והתרגיל הוא `hw4`. החליפו לקוד ולתרגיל שלכם.

עובדים עם שני מאגרים:

| שם | מה זה | מה עושים איתו |
|---|---|---|
| `upstream` | המאגר של הקורס, `yishulman/cyber2027` | רק מושכים ממנו |
| `origin` | ה-fork שלכם, העותק האישי ב-GitHub | שולחים אליו |

## פעם אחת בלבד

### מחברים את המחשב לשני המאגרים

עוד אין לכם fork? לוחצים **Fork** בדף של המאגר של הקורס. עוד אין עותק במחשב? `git clone` לכתובת של ה-fork **שלכם**.

מתוך התיקייה של המאגר במחשב:

```bash
git remote add upstream https://github.com/yishulman/cyber2027
git remote -v
```

ליד `origin` צריך להופיע שם המשתמש שלכם, וליד `upstream` צריך להופיע `yishulman`. אם כתוב `remote upstream already exists`, הכול בסדר וממשיכים.

### מסתירים את כתובת המייל

כדי שהכתובת שלכם לא תופיע במאגר:

1. ב-GitHub: **Settings**, ואז **Emails**, ומסמנים **Keep my email addresses private**. באותו דף מופיעה כתובת שמסתיימת ב-`users.noreply.github.com`.
2. במחשב, עם הכתובת הזו:

```bash
git config --global user.email "הכתובת-מ-GitHub"
git config --global user.name "student05"
```

אל תכתבו את השם שלכם בקבצים. הקוד `student05` מספיק.

## בכל תרגיל

**1. פותחים branch חדש ונקי מהמאגר של הקורס**

```bash
git fetch upstream
git switch -c student05-hw4 upstream/main
```

לא עובדים על `main` ולא מתחילים ממנו. ב-`main` של ה-fork נשארים קבצים מתרגילים קודמים, והם ייכנסו ל-Pull Request.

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

נכנסים ל-fork שלכם ב-GitHub ולוחצים **Compare & pull request**. לפני ששולחים בודקים:

- משמאל: `base repository: yishulman/cyber2027` ו-`base: main`.
- מימין: ה-fork שלכם, ו-`compare: student05-hw4`. אם כתוב שם `main`, בוחרים את ה-branch הנכון.
- ברשימת הקבצים למטה מופיעים רק קבצים מ-`students/student05/hw4/`.

לוחצים **Create pull request**. בתחתית הדף מופיעות הבדיקות. לפעמים הן מחכות לאישור של המורה, וזה תקין:

| בדיקה | מה היא בודקת |
|---|---|
| Submission check | הקבצים במקום הנכון |
| HW4 tests | הקוד עובד |

שתיהן ירוקות? ההגשה התקבלה. אחת אדומה? מתקנים, ושולחים שוב `commit` ו-`push` לאותו branch. **לא** פותחים Pull Request נוסף, אלא אם המורה סגר את הקודם.

## מגישים דרך האתר, בלי git במחשב?

גם באתר מתחילים מ-branch נקי:

1. ב-fork שלכם פותחים את תפריט ה-branches, לוחצים **View all branches** ואז **New branch**.
2. בשם כותבים `student05-hw4`. תחת **Source** בוחרים את המאגר `yishulman/cyber2027` ואת `main`.
3. עוברים ל-branch החדש, נכנסים לתיקייה `students/student05/hw4`, ולוחצים **Add file** ואז **Upload files**.
4. פותחים Pull Request כמו בשלב 5.

## משהו השתבש?

| מה רואים | מה עושים |
|---|---|
| קובץ נמצא בתיקייה הראשית, או ישירות ב-`student05` | `git mv solution.py students/student05/hw4/solution.py` |
| העליתם `venv` או `.idea` | `git rm -r --cached students/student05/hw4/venv` |
| הבדיקה HW4 tests לא הופיעה בכלל | אין קבצים בתיקייה `hw4` שלכם. בדקו את המיקום. |
| שיניתם בטעות קובץ של המורה או של תלמיד אחר | `git checkout upstream/main -- הנתיב-של-הקובץ` |
| ב-Pull Request מופיעים קבצים מתרגילים אחרים | ה-branch נפתח מ-`main` שלכם. ראו "מתחילים מחדש" |
| ה-push נדחה כי אין הרשאה | מריצים `git remote -v`. אם ליד `origin` כתוב `yishulman`, מריצים `git remote set-url origin הכתובת-של-ה-fork-שלכם` |
| הכול התבלבל | ראו "מתחילים מחדש" |

אחרי כל תיקון: `git commit -m "fix"` ואז `git push`.

### מתחילים מחדש

1. מעתיקים את התיקייה `students/student05/hw4` למקום אחר במחשב, מחוץ למאגר.
2. פותחים branch נקי:

```bash
git fetch upstream
git switch -c student05-hw4-new upstream/main
```

3. מחזירים את התיקייה למקום, וממשיכים משלב 3. ב-`git push` כותבים את השם החדש, `student05-hw4-new`.
4. סוגרים את ה-Pull Request הישן עם הכפתור **Close pull request**.

</div>

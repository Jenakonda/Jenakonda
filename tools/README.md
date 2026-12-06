# tools — генератори ризо-ілюстрацій профілю

Скрипти малюють три анімовані SVG у папку `../assets/`:

| Скрипт | Що створює |
|---|---|
| `banner.py` | `assets/banner.svg` — постер «HAPPY B-DAY? (i guess)» з тортом |
| `invite.py` | `assets/invitation.svg` (картка «YOU'RE (NOT) INVITED») і `assets/footer.svg` |
| `riso.py` | «рушій» ризографії: фарби, растр, зерно паперу (сам нічого не малює) |

## Запуск

```bash
cd tools
pip install -r requirements.txt     # numpy + pillow
python banner.py
python invite.py
```

Потім закомить оновлені файли з `assets/`. Папка `build/` — тимчасові шари, її комітити не треба.

## Що де міняти

**Кольори фарб** — `riso.py`, словник `INKS` (pink / orange / navy) і `PAPER`. Міняються одразу в усіх трьох картинках.

**Тексти банера** — `banner.py`, блок `# typography`:
- `'JENAKONDA PRESENTS  —  A PARTY FOR ONE'` — верхній рядок
- `'HAPPY'`, `'B-DAY?'` — великі слова (розмір шрифту: `font('black', 150)`)
- `'(i guess)'` — примітка
- `'+1 YEAR    +0 GUESTS    +999 BUGS'` — нижній рядок
- `'RISO · 3 INKS · KYIV · EDITION OF 1'` — підпис у куті

**Рядки запрошення** — `invite.py`, список `rows_`. Кожен рядок — `('КЛЮЧ', 'значення', КОЛІР)`, де колір — `NAVY`, `OR` (помаранчевий) або `PINK`. Довжина значення — до ~45 символів, інакше заїде на штамп.

Там же:
- `title` — заголовок картки
- `NO SHOWS` / `— 0 / 0 RSVP —` — текст штампа
- `ADMIT ONE · ...` — нижній підпис
- `CYC` — тривалість циклу анімації друку (секунди)

**Футер** — `invite.py`, блок `# footer`: `THANKS FOR (NOT) COMING` і `NEXT ISSUE: ...`.

**Ілюстрація** — `banner.py`, блок `# illustration`. Кожна фарба — окрема «форма друку» (`pink`, `orange`, `navy`), на яку малюються фігури:
```python
orange.rect((x0, y0, x1, y1), 1.0)   # 1.0 = суцільна фарба, 0.3 = світлий растр
navy.outline_poly([...], 4)          # контур товщиною 4
pink.ellipse((x0, y0, x1, y1), 0.6)
```
Полотно 1280×448. Місця, де фарби перекриваються, змішуються самі (як у справжньому друці).

**Анімації** — CSS усередині SVG (кінець `banner.py`, змінна `svg`): `.flame` (свічка), `.smoke` (дим), `.balloon` (кулька), `.cf` (конфеті), `.bp` / `.bo` (тремтіння шарів).

## Шрифти

Archivo Black і Space Mono (папка `fonts/`), обидва під ліцензією SIL Open Font License — можна вільно використовувати.

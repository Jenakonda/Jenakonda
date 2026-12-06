# tools — генератори ризо-ілюстрацій профілю

Скрипти малюють три анімовані SVG у папку `../assets/`:

| Скрипт | Що створює |
|---|---|
| `banner.py` | `assets/banner.svg` — постер «HAPPY B-DAY? (i guess)» з тортом |
| `invite.py` | `assets/invitation.svg` (картка «YOU'RE (NOT) INVITED») і `assets/footer.svg` |
| `stats.py` | картка «THE SCOREBOARD» з твоєю реальною статистикою (запускається щоночі в GitHub Actions) |
| `party_snake.py` | «WHO ATE THE CAKE?» — змійка в ковпачку їсть сітку комітів (теж в Actions) |
| `dividers.py` | смужки-розділювачі з рваного паперу (`divider_cut`, `divider_garland`, `divider_wave`, `divider_crumbs`) |
| `riso.py` | «рушій» ризографії: фарби, растр, зерно паперу (сам нічого не малює) |

## Запуск

```bash
cd tools
pip install -r requirements.txt     # numpy + pillow
python banner.py
python invite.py
python dividers.py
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

## Статистика і змійка

Їх не треба запускати вручну: це робить `.github/workflows/snake.yml` щоночі (і після кожного коміту), результат падає в гілку `output`. Перевірити вигляд локально можна на демо-даних:

```bash
python stats.py --demo --out stats_demo.svg
python party_snake.py --demo --out snake_demo.svg
```

У `party_snake.py`: `SPEED` — швидкість змійки, `N` — довжина гірлянди, `STYLE` — розміри й кольори «крихт».

## Шрифти

Archivo Black і Space Mono (папка `fonts/`), обидва під ліцензією SIL Open Font License — можна вільно використовувати.

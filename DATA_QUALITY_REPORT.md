# Отчёт о качестве данных — English Trainer

Создаётся `tests/check_units.py` из `data/words.csv` + `data/units.jsonl`. Руками не править.

Статусы: **rich** — значения, 5+ примеров (6+ для фразовых глаголов и многозначных) с переводом, формы; **migrated** — только старые данные (один пример, одно значение), ещё не обработано.
Два вида примеров — их нельзя путать:

- **реальные** (извлечённые) — цитаты из фильмов, сериалов, выступлений TED, книг и новостей (`data/corpus/`, подробности и метрики по партиям — `data/corpus/reports/`). Скрипт сверил текст с источником (verified_source); значение в контексте и перевод проверены моделью; человеком — нет;
- **синтетические** — написаны для колоды (это не цитаты), проверены только автоматически: целевая форма есть в предложении, пропуск не оставляет подсказку, есть перевод, нет повторов.

Если у слова есть реальные примеры, карточка показывает **только их**; синтетические остаются в данных, пока слово не обработано корпусом. **Ни один пример не помечен как проверенный человеком.**

## Итог

| | |
|---|---|
| Учебных единиц (слова и выражения) | 1278 |
| Обработано (rich) | 0 (0%) |
| Ещё не обработано (migrated) | 1278 |
| Слов на реальных примерах | 25 |
| Реальных примеров в карточках | 205 (всего извлечено 205, на проверке 80) |
| — из них сверено с источником скриптом | 0 |
| — перевод из источника / перевод модели | 125 / 80 |
| Синтетических примеров в карточках (слова без корпуса) | 0 |
| Проверено человеком | 0 |
| Многозначных единиц | 24 |
| Примеров отложено на проверку | 0 |
| Ошибок | 0 |
| Предупреждений | 1 |

## Нужно посмотреть человеку

- «other»: сомнение — «the other day» обычно значит «на днях» (в прошлом), а не «в другой раз» — пример нужно заменить

## По каждой единице

| # | English | Уровень | Статус | Значений | Примеры в карточке | С переводом | Заметки |
|---|---|---|---|---|---|---|---|
| 1 | approach | B1-B2 | full | 2 | реальные 10 | 10 |  |
| 2 | issue | B1-B2 | full | 2 | реальные 9 | 9 |  |
| 3 | outcome | B1-B2 | full | 1 | реальные 7 | 7 |  |
| 4 | to improve | B1-B2 | full | 1 | реальные 7 | 7 |  |
| 5 | to persuade | B1-B2 | full | 1 | реальные 7 | 7 |  |
| 6 | requirement | B1-B2 | full | 1 | реальные 7 | 7 |  |
| 7 | capable | B1-B2 | full | 1 | реальные 8 | 8 |  |
| 8 | purpose | B1-B2 | full | 2 | реальные 12 | 12 |  |
| 9 | consistent | B1-B2 | full | 2 | реальные 9 | 9 |  |
| 10 | trade-off | Pro | full | 1 | реальные 6 | 6 |  |
| 11 | repetitive | B1-B2 | full | 1 | реальные 6 | 6 |  |
| 12 | arrogant | B1-B2 | full | 1 | реальные 7 | 7 |  |
| 13 | constraint | B2-C1 | full | 2 | реальные 10 | 10 |  |
| 14 | pacing | B2-C1 | full | 2 | реальные 8 | 8 |  |
| 15 | reunion | B1-B2 | full | 1 | реальные 7 | 7 |  |
| 16 | consumer | B1-B2 | full | 1 | реальные 7 | 7 |  |
| 17 | to edit | B1-B2 | full | 2 | реальные 9 | 9 |  |
| 18 | reluctant | B1-B2 | full | 1 | реальные 7 | 7 |  |
| 19 | to come across | B2-C1 | full | 2 | реальные 11 | 11 |  |
| 20 | to come up with | B1-B2 | full | 2 | реальные 10 | 10 |  |
| 21 | to come down with | B2-C1 | full | 1 | реальные 7 | 7 |  |
| 22 | to be | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 23 | to clarify | B1-B2 | full | 1 | реальные 7 | 7 |  |
| 24 | to take for granted | B1-B2 | full | 2 | реальные 9 | 9 |  |
| 25 | to bring about | B2-C1 | full | 1 | реальные 9 | 9 |  |
| 26 | eventually | B1-B2 | full | 1 | реальные 9 | 9 |  |
| 27 | to cut down on | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 28 | to have | A1-A2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 29 | to get rid of | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 30 | to assign | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 31 | to back up | B2-C1 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 32 | thorough | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 33 | to back out | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 34 | to do | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 35 | to figure out | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 36 | to stand out | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 37 | feedback | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 38 | affordable | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 39 | to stand up for | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 40 | to make | A1-A2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 41 | to make sense | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 42 | to look up to | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 43 | other | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 | «the other day» обычно значит «на днях» (в прошлом), а не «в другой раз» — пример нужно заменить |
| 44 | nevertheless | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 45 | to adjust | B1-B2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 46 | well | A1-A2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 47 | to look down on | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 48 | to go | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 49 | because | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 50 | to give up | B1-B2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 51 | to let down | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 52 | just | A1-A2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 53 | to put off | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 54 | to get away with | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 55 | also | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 56 | to align | Pro | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 57 | to come | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 58 | only | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 59 | to call off | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 60 | to get on with | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 61 | most | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 62 | to turn down | B1-B2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 63 | to get by | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 64 | to mean | A1-A2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 65 | to get | A1-A2 | insufficient_authentic_data | 3 | синтетические 0 | 0 |  |
| 66 | flexible | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 67 | even | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 68 | to look forward to | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 69 | to go through | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 70 | such | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 71 | to look after | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 72 | to turn out | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 73 | last | A1-A2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 74 | to take | A1-A2 | insufficient_authentic_data | 3 | синтетические 0 | 0 |  |
| 75 | to find out | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 76 | really | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 77 | to meet a deadline | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 78 | to keep up with | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 79 | between | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 80 | to run out of | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 81 | to make up for | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 82 | a lot of | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 83 | to give | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 84 | to get along with | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 85 | own | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 86 | to rule out | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 87 | draft | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 88 | little | A1-A2 | insufficient_authentic_data | 2 | синтетические 0 | 0 |  |
| 89 | to get over | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 90 | to tweak | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 91 | to sort out | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 92 | to know | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 93 | another | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 94 | to set up | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 95 | to take over | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 96 | to become | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 97 | to evaluate | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 98 | to take up | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 99 | interest | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 100 | to take after | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 101 | to think | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 102 | next | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 103 | first | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 104 | to take off | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 105 | to wear off | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 106 | where | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 107 | while | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 108 | to bring up | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 109 | much | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 110 | to reach out | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 111 | to include | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 112 | many | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 113 | to put forward | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 114 | to see | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 115 | before | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 116 | report | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 117 | to grow up | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 118 | great | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 119 | to give in | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 120 | around | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 121 | number | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 122 | to show up | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 123 | to hold on | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 124 | school | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 125 | to seem | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 126 | accurate | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 127 | high | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 128 | to look | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 129 | kind | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 130 | why | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 131 | to deal with | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 132 | to hang out | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 133 | book | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 134 | every | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 135 | to put up with | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 136 | month | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 137 | to drop by | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 138 | during | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 139 | business | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 140 | to watch | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 141 | to get stuck | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 142 | word | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 143 | to begin | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 144 | to carry on | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 145 | to build | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 146 | to drop out | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 147 | since | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 148 | plan | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 149 | to work out | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 150 | to fall out | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 151 | hour | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 152 | few | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 153 | to want | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 154 | student | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 155 | to point out | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 156 | early | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 157 | head | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 158 | to resolve | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 159 | seamless | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 160 | person | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 161 | state | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 162 | to fall behind | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 163 | night | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 164 | to look up | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 165 | area | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 166 | force | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 167 | to fall through | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 168 | to need | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 169 | bit | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 170 | large | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 171 | to run into | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 172 | language | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 173 | burnout | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 174 | without | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 175 | town | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 176 | to overlap | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 177 | to put up | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 178 | top | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 179 | order | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 180 | to catch up | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 181 | colour | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 182 | to override | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 183 | market | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 184 | note | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 185 | to pick up | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 186 | to like | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 187 | to create | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 188 | service | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 189 | to address | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 190 | game | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 191 | to check in | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 192 | against | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 193 | to receive | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 194 | to overwrite | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 195 | to show off | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 196 | body | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 197 | second | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 198 | to sign up | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 199 | team | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 200 | to talk into | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 201 | though | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 202 | black | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 203 | to bear | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 204 | to love | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 205 | downside | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 206 | to regard | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 207 | research | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 208 | result | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 209 | foot | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 210 | to fill in | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 211 | war | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 212 | current | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 213 | to think over | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 214 | example | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 215 | century | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 216 | account | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 217 | to break down | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 218 | particularly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 219 | to make out | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 220 | major | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 221 | cell | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 222 | to offer | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 223 | to say | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 224 | art | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 225 | above | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 226 | to break up | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 227 | plant | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 228 | to lead | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 229 | condition | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 230 | to paint | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 231 | to hand over | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 232 | to set off | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 233 | to press | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 234 | certain | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 235 | far | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 236 | to fit | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 237 | to achieve | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 238 | main | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 239 | guy | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 240 | to acknowledge | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 241 | face | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 242 | wall | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 243 | to die | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 244 | to tell | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 245 | direct | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 246 | to accomplish | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 247 | to describe | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 248 | success | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 249 | less | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 250 | to avoid | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 251 | clearly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 252 | especially | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 253 | scope | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 254 | lack | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 255 | until | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 256 | strong | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 257 | review | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 258 | to anticipate | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 259 | to speak | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 260 | to depend | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 261 | to rise | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 262 | form | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 263 | race | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 264 | to afford | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 265 | girl | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 266 | to recognize | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 267 | to assume | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 268 | level | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 269 | to gain | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 270 | community | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 271 | to allow | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 272 | tree | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 273 | to ensure | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 274 | else | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 275 | to argue | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 276 | member | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 277 | to implement | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 278 | board | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 279 | particular | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 280 | to ask | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 281 | mark | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 282 | able | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 283 | to join | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 284 | church | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 285 | to admit | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 286 | to emphasize | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 287 | item | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 288 | detail | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 289 | support | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 290 | to prove | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 291 | to suggest | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 292 | difference | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 293 | season | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 294 | to hesitate | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 295 | whether | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 296 | floor | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 297 | step | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 298 | to answer | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 299 | stuff | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 300 | to maintain | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 301 | true | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 302 | wide | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 303 | to refer | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 304 | present | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 305 | to expect | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 306 | unclear | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 307 | anyone | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 308 | to draw | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 309 | directly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 310 | to struggle | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 311 | below | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 312 | heavy | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 313 | quite | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 314 | white | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 315 | to remove | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 316 | doctor | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 317 | to accept | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 318 | to conduct | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 319 | to cope with | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 320 | statement | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 321 | equipment | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 322 | date | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 323 | term | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 324 | title | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 325 | link | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 326 | to work | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 327 | extra | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 328 | customer | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 329 | to introduce | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 330 | chair | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 331 | to refuse | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 332 | least | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 333 | sample | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 334 | to marry | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 335 | front | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 336 | to deliver | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 337 | to follow through | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 338 | strike | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 339 | connection | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 340 | to postpone | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 341 | to explain | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 342 | to collect | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 343 | to seek | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 344 | age | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 345 | to inform | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 346 | to reduce | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 347 | ability | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 348 | straight | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 349 | outside | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 350 | to overcome | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 351 | appeal | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 352 | hospital | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 353 | low | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 354 | highly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 355 | teacher | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 356 | quickly | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 357 | to trust | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 358 | to live | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 359 | to increase | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 360 | wonderful | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 361 | agreement | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 362 | land | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 363 | flat | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 364 | within | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 365 | to release | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 366 | absolutely | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 367 | to overlook | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 368 | charge | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 369 | flow | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 370 | solution | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 371 | to outline | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 372 | additional | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 373 | public | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 374 | popular | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 375 | farm | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 376 | finally | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 377 | to require | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 378 | negative | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 379 | fear | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 380 | to tend to | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 381 | relative | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 382 | to enjoy | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 383 | to aim | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 384 | pair | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 385 | possible | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 386 | to eat | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 387 | double | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 388 | serious | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 389 | death | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 390 | leg | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 391 | to manage | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 392 | target | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 393 | to observe | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 394 | rather | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 395 | nice | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 396 | sentence | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 397 | degree | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 398 | to deserve | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 399 | truth | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 400 | to mention | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 401 | to pull | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 402 | nobody | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 403 | amount | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 404 | view | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 405 | to examine | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 406 | red | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 407 | to provide | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 408 | to lay | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 409 | picture | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 410 | husband | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 411 | to reply | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 412 | to fix | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 413 | parent | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 414 | to display | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 415 | access | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 416 | boy | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 417 | perfect | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 418 | to consider | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 419 | movement | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 420 | slightly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 421 | to drink | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 422 | couple | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 423 | overall | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 424 | to treat | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 425 | hard | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 426 | to intend | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 427 | to remind | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 428 | loss | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 429 | to respond | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 430 | to act | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 431 | to confirm | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 432 | slow | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 433 | modern | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 434 | party | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 435 | regular | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 436 | quality | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 437 | treatment | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 438 | physical | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 439 | to rely on | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 440 | stakeholder | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 441 | apart | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 442 | supply | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 443 | round | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 444 | to suit | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 445 | local | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 446 | village | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 447 | to reveal | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 448 | to convince | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 449 | road | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 450 | peace | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 451 | natural | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 452 | to sleep | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 453 | to decline | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 454 | story | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 455 | to express | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 456 | decade | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 457 | list | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 458 | to complain | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 459 | to launch | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 460 | to indicate | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 461 | to blame | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 462 | to warn | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 463 | to wish | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 464 | to attend | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 465 | favour | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 466 | almost | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 467 | to apologize | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 468 | dry | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 469 | brother | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 470 | kid | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 471 | spot | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 472 | to claim | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 473 | score | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 474 | horse | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 475 | to continue | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 476 | education | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 477 | heat | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 478 | beyond | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 479 | feasible | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 480 | excited | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 481 | to buy | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 482 | fish | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 483 | reader | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 484 | to measure | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 485 | whole | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 486 | importance | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 487 | to promise | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 488 | to appreciate | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 489 | distance | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 490 | to kill | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 491 | trouble | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 492 | guide | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 493 | to estimate | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 494 | yet | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 495 | to grant | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 496 | middle | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 497 | to serve | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 498 | to feed | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 499 | to commit | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 500 | to suffer | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 501 | mistake | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 502 | to pay | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 503 | certainly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 504 | to satisfy | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 505 | deep | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 506 | rate | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 507 | chief | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 508 | to prevent | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 509 | except | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 510 | cool | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 511 | field | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 512 | to put together | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 513 | wave | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 514 | star | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 515 | to care | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 516 | south | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 517 | security | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 518 | generally | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 519 | surface | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 520 | to encourage | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 521 | to pretend | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 522 | library | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 523 | seat | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 524 | air | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 525 | excellent | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 526 | effect | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 527 | to throw | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 528 | lift | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 529 | to settle | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 530 | trade | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 531 | to advertise | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 532 | task | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 533 | to open | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 534 | to select | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 535 | ever | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 536 | positive | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 537 | to surround | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 538 | news | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 539 | to waste | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 540 | extent | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 541 | option | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 542 | experience | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 543 | river | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 544 | to vote | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 545 | box | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 546 | annual | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 547 | anything | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 548 | to streamline | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 549 | fully | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 550 | huge | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 551 | stage | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 552 | entire | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 553 | to close | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 554 | message | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 555 | crowd | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 556 | cause | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 557 | space | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 558 | corner | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 559 | quarter | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 560 | opportunity | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 561 | shift | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 562 | awareness | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 563 | baby | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 564 | quick | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 565 | to realize | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 566 | past | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 567 | to spread | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 568 | successful | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 569 | opinion | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 570 | driver | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 571 | single | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 572 | to sing | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 573 | ball | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 574 | benefit | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 575 | power | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 576 | to cry | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 577 | doubt | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 578 | society | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 579 | introduction | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 580 | to help | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 581 | to propose | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 582 | north | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 583 | robust | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 584 | choice | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 585 | senior | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 586 | argument | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 587 | nothing | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 588 | to emerge | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 589 | decision | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 590 | adult | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 591 | map | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 592 | to save | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 593 | burden | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 594 | island | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 595 | to fly | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 596 | to return | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 597 | to survive | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 598 | common | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 599 | obviously | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 600 | flight | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 601 | advice | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 602 | concern | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 603 | left | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 604 | bill | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 605 | demand | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 606 | to solve | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 607 | matter | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 608 | to search | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 609 | neighbour | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 610 | to wait | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 611 | due | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 612 | background | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 613 | separate | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 614 | knowledge | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 615 | traffic | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 616 | value | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 617 | speech | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 618 | tool | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 619 | to complete | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 620 | willing | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 621 | improvement | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 622 | dog | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 623 | contribution | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 624 | circumstance | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 625 | to lie | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 626 | throughout | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 627 | smoke | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 628 | to record | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 629 | skill | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 630 | rain | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 631 | to dress | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 632 | ground | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 633 | lesson | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 634 | bottleneck | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 635 | profit | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 636 | brain | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 637 | to stay | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 638 | animal | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 639 | funny | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 640 | to guess | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 641 | evidence | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 642 | to contribute | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 643 | to find | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 644 | fun | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 645 | failure | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 646 | to exist | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 647 | several | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 648 | schedule | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 649 | to protect | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 650 | goal | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 651 | speaker | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 652 | similar | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 653 | disease | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 654 | to adopt | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 655 | to be swamped | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 656 | light | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 657 | to combine | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 658 | balance | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 659 | to fight | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 660 | mountain | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 661 | workaround | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 662 | damage | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 663 | to hide | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 664 | feature | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 665 | fine | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 666 | marriage | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 667 | hair | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 668 | to develop | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 669 | meal | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 670 | reason | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 671 | to reflect | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 672 | colleague | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 673 | former | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 674 | edge case | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 675 | bag | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 676 | exercise | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 677 | to share | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 678 | to repeat | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 679 | wife | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 680 | useful | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 681 | equal | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 682 | impact | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 683 | to lose | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 684 | expression | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 685 | income | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 686 | to prepare | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 687 | plus | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 688 | real | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 689 | property | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 690 | extremely | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 691 | redundant | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 692 | to discuss | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 693 | owner | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 694 | previous | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 695 | challenge | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 696 | plane | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 697 | letter | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 698 | dark | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 699 | lady | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 700 | response | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 701 | insight | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 702 | duty | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 703 | to imagine | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 704 | attitude | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 705 | strength | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 706 | voice | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 707 | to earn | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 708 | to connect | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 709 | subject | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 710 | to remember | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 711 | to arrange | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 712 | daughter | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 713 | to suppose | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 714 | payment | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 715 | behaviour | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 716 | post | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 717 | unfortunately | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 718 | half | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 719 | to apply | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 720 | brief | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 721 | newspaper | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 722 | to roll back | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 723 | bird | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 724 | to bring sb up to speed | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 725 | to define | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 726 | to demonstrate | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 727 | fire | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 728 | clear | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 729 | chapter | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 730 | conclusion | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 731 | priority | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 732 | secret | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 733 | to compare | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 734 | clock | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 735 | novel | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 736 | habit | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 737 | future | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 738 | to burn | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 739 | everybody | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 740 | court | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 741 | pleasure | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 742 | to roll out | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 743 | to perform | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 744 | suggestion | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 745 | to forget | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 746 | store | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 747 | to gather | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 748 | memory | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 749 | ago | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 750 | mostly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 751 | relationship | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 752 | green | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 753 | earth | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 754 | poor | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 755 | to crash | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 756 | desire | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 757 | song | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 758 | to remain | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 759 | to promote | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 760 | to laugh | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 761 | object | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 762 | currently | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 763 | to reassure | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 764 | range | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 765 | to employ | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 766 | ring | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 767 | arm | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 768 | path | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 769 | among | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 770 | to discover | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 771 | topic | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 772 | environment | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 773 | heart | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 774 | beach | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 775 | dead | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 776 | to freeze | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 777 | to attract | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 778 | to win | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 779 | afternoon | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 780 | to engage | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 781 | source | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 782 | to understand | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 783 | powerful | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 784 | to prefer | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 785 | advantage | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 786 | flower | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 787 | employee | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 788 | to extend | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 789 | aid | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 790 | to involve | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 791 | shortage | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 792 | twice | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 793 | possibility | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 794 | simply | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 795 | fresh | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 796 | bottom line | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 797 | direction | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 798 | delay | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 799 | period | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 800 | fast | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 801 | safety | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 802 | variety | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 803 | salary | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 804 | quiet | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 805 | scalable | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 806 | daily | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 807 | insurance | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 808 | foreign | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 809 | type | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 810 | nurse | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 811 | clothes | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 812 | threat | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 813 | to divide | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 814 | surprise | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 815 | screen | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 816 | length | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 817 | to learn | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 818 | sound | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 819 | investigation | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 820 | to dance | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 821 | pretty | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 822 | package | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 823 | deadline | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 824 | completely | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 825 | somewhere | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 826 | user-friendly | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 827 | recently | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 828 | to expand | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 829 | responsibility | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 830 | moment | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 831 | to jump | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 832 | to procrastinate | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 833 | sister | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 834 | weapon | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 835 | to affect | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 836 | trend | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 837 | relatively | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 838 | rock | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 839 | sale | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 840 | host | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 841 | recent | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 842 | dream | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 843 | winter | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 844 | effort | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 845 | wealth | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 846 | broad | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 847 | nor | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 848 | to relate | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 849 | to tire | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 850 | further | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 851 | easily | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 852 | spring | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 853 | to teach | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 854 | to miss | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 855 | spirit | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 856 | garden | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 857 | consequence | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 858 | lunch | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 859 | general | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 860 | ahead | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 861 | actual | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 862 | private | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 863 | to troubleshoot | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 864 | pool | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 865 | to cross | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 866 | hands-on | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 867 | battle | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 868 | everyone | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 869 | weight | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 870 | cash | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 871 | to appear | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 872 | mood | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 873 | award | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 874 | proposal | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 875 | to worry | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 876 | coach | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 877 | available | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 878 | conversation | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 879 | strange | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 880 | full | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 881 | summer | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 882 | possibly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 883 | shape | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 884 | guilt | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 885 | accident | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 886 | to study | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 887 | sea | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 888 | to represent | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 889 | perhaps | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 890 | immediately | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 891 | reliable | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 892 | key | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 893 | to smile | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 894 | pressure | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 895 | to add | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 896 | to replace | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 897 | inside | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 898 | accountable | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 899 | judge | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 900 | responsible | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 901 | to contain | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 902 | suddenly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 903 | to pass | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 904 | patience | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 905 | favourite | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 906 | to notice | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 907 | to read | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 908 | difficulty | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 909 | to produce | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 910 | nature | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 911 | purchase | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 912 | reasonable | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 913 | significant | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 914 | to shoot | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 915 | exactly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 916 | to sell | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 917 | to announce | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 918 | suitable | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 919 | worker | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 920 | independent | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 921 | to fine-tune | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 922 | law | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 923 | to recommend | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 924 | whatever | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 925 | sufficient | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 926 | survey | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 927 | to write | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 928 | necessary | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 929 | to stick | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 930 | everything | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 931 | aware | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 932 | request | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 933 | growth | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 934 | efficient | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 935 | rich | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 936 | to cover | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 937 | influence | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 938 | wind | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 939 | confident | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 940 | relevant | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 941 | none | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 942 | respect | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 943 | paper | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 944 | exchange | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 945 | to overthink | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 946 | various | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 947 | famous | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 948 | to listen | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 949 | position | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 950 | blood | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 951 | attempt | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 952 | comfortable | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 953 | appropriate | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 954 | relieved | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 955 | son | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 956 | to count | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 957 | near | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 958 | convenient | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 959 | writer | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 960 | simple | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 961 | grateful | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 962 | to invite | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 963 | human | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 964 | bed | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 965 | to mix | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 966 | to hear | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 967 | to sign off on | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 968 | correct | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 969 | to hit | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 970 | situation | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 971 | to beat | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 972 | obvious | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 973 | to establish | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 974 | to copy | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 975 | anxious | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 976 | staff | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 977 | to handle | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 978 | indeed | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 979 | curious | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 980 | glass | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 981 | accuracy | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 982 | size | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 983 | trial | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 984 | activity | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 985 | cautious | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 986 | to ride | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 987 | addition | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 988 | to call | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 989 | event | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 990 | to determine | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 991 | self-conscious | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 992 | likely | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 993 | to fail | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 994 | special | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 995 | bias | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 996 | player | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 997 | challenging | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 998 | average | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 999 | to enter | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1000 | demanding | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1001 | to send | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1002 | to occur | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1003 | to pitch | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1004 | essential | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1005 | alone | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1006 | overwhelmed | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1007 | disappointed | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1008 | straightforward | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1009 | to bring | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1010 | embarrassed | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1011 | versatile | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1012 | sophisticated | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1013 | exhausted | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1014 | specific | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1015 | to put | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1016 | upset | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1017 | vague | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1018 | to justify | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1019 | rude | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1020 | valid | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1021 | to start | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1022 | polite | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1023 | to scale up | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1024 | vivid | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1025 | tedious | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1026 | patient | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1027 | workload | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1028 | tough | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1029 | to finish | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1030 | however | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1031 | to sync up | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1032 | to proceed | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1033 | genuine | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1034 | therefore | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1035 | to follow up | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1036 | generous | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1037 | to stop | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1038 | otherwise | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1039 | to touch base | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1040 | inevitable | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1041 | although | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1042 | to loop in | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1043 | to try | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1044 | unless | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1045 | to push back | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1046 | eager | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1047 | actually | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1048 | to wrap up | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1049 | fluent | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1050 | to use | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1051 | probably | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1052 | to walk sb through | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1053 | awkward | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1054 | nearly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1055 | to run late | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1056 | complicated | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1057 | to feel | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1058 | hardly | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1059 | to be on track | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1060 | lately | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1061 | to be on hold | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1062 | moreover | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1063 | to leave | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1064 | instead | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1065 | heads-up | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1066 | whereas | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1067 | anyway | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1068 | ASAP | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1069 | despite | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1070 | to arrive | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1071 | according to | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1072 | FYI | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1073 | meanwhile | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1074 | to make a decision | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1075 | ETA | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1076 | apparently | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1077 | to meet | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1078 | to pay attention | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1079 | bandwidth | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1080 | approximately | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1081 | to take part in | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1082 | to take ownership | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1083 | gradually | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1084 | to visit | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1085 | to take place | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1086 | to raise a concern | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1087 | thoroughly | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1088 | to keep in touch | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1089 | to get back to sb | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1090 | definitely | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1091 | to travel | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1092 | to be about to | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1093 | to be up for | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1094 | deliberately | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1095 | to be used to | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1096 | on my end | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1097 | regardless | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1098 | to walk | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1099 | worth it | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1100 | it's a known issue | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1101 | as long as | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1102 | it depends | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1103 | good catch | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1104 | as soon as | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1105 | to run | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1106 | no wonder | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1107 | good call | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1108 | to make ends meet | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1109 | by the way | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1110 | to make a point | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1111 | to keep an eye on | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1112 | to drive | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1113 | on purpose | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1114 | to get the hang of | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1115 | in advance | B1-B2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1116 | to prioritize | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1117 | to break the ice | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1118 | to play | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1119 | to delegate | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1120 | to be on the same page | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1121 | to negotiate | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1122 | to be on the safe side | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1123 | to cook | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1124 | to keep sb posted | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1125 | to cut corners | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1126 | no worries | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1127 | to call it a day | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1128 | to clean | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1129 | to brainstorm | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1130 | under the weather | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1131 | deliverable | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1132 | over the moon | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1133 | to wash | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1134 | milestone | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1135 | out of the blue | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1136 | once in a blue moon | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1137 | to sit | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1138 | to ship | Pro | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1139 | a piece of cake | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1140 | a pain in the neck | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1141 | to stand | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1142 | no big deal | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1143 | to be up to | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1144 | to wake up | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1145 | to be fed up with | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1146 | to be keen on | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1147 | to get up | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1148 | it's on me | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1149 | fair enough | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1150 | to turn on | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1151 | that makes two of us | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1152 | not my cup of tea | B2-C1 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1153 | to turn off | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1154 | to look for | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1155 | to show | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1156 | to change | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1157 | to choose | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1158 | to decide | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1159 | to move | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1160 | to cost | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1161 | to spend | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1162 | to rest | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1163 | to hope | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1164 | to believe | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1165 | to happen | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1166 | to agree | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1167 | time | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1168 | day | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1169 | week | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1170 | year | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1171 | morning | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1172 | evening | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1173 | weekend | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1174 | people | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1175 | man | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1176 | woman | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1177 | child | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1178 | friend | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1179 | family | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1180 | mother | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1181 | father | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1182 | home | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1183 | house | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1184 | room | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1185 | kitchen | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1186 | door | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1187 | window | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1188 | table | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1189 | car | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1190 | bus | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1191 | train | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1192 | street | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1193 | city | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1194 | country | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1195 | money | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1196 | price | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1197 | shop | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1198 | job | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1199 | food | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1200 | water | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1201 | breakfast | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1202 | dinner | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1203 | question | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1204 | problem | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1205 | idea | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1206 | phone | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1207 | name | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1208 | weather | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1209 | holiday | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1210 | trip | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1211 | ticket | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1212 | place | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1213 | way | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1214 | thing | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1215 | life | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1216 | world | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1217 | health | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1218 | good | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1219 | bad | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1220 | big | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1221 | small | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1222 | new | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1223 | old | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1224 | young | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1225 | long | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1226 | short | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1227 | easy | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1228 | difficult | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1229 | hot | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1230 | cold | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1231 | warm | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1232 | cheap | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1233 | expensive | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1234 | free | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1235 | busy | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1236 | tired | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1237 | hungry | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1238 | happy | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1239 | sad | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1240 | beautiful | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1241 | interesting | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1242 | important | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1243 | ready | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1244 | sure | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1245 | right | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1246 | wrong | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1247 | different | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1248 | same | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1249 | always | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1250 | never | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1251 | often | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1252 | sometimes | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1253 | usually | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1254 | already | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1255 | still | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1256 | again | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1257 | soon | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1258 | now | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1259 | today | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1260 | tomorrow | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1261 | yesterday | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1262 | here | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1263 | there | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1264 | very | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1265 | too | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1266 | maybe | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1267 | together | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1268 | thank you | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1269 | please | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1270 | you're welcome | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1271 | excuse me | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1272 | sorry | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1273 | of course | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1274 | see you | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1275 | good luck | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1276 | never mind | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1277 | How are you? | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |
| 1278 | What time is it? | A1-A2 | insufficient_authentic_data | 1 | синтетические 0 | 0 |  |

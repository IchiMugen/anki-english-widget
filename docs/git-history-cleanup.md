# План очистки истории Git (корпус TED в приватном репозитории)

**Статус: подготовлено, НЕ выполнено.** Переписывание истории и force-push — только после отдельного «да».

## Что попало в историю

Проверено 2026-11-26 по всем объектам репозитория (`git rev-list --objects --all`):

| Файл | Размер | Коммиты |
|---|---|---|
| corpus_raw/ted2020/TED2020.en-ru.ru | 65,2 МБ | 4437369, 0a30989 (автосинхронизация 26.11 21:07–21:08) |
| corpus_raw/ted2020/TED2020.en-ru.en | 37,2 МБ | те же |
| corpus_raw/ted2020/en-ru.zip | 31,6 МБ | те же |
| corpus_raw/ted2020/TED2020.en-ru.xml | 11,9 МБ | те же |
| corpus_raw/ted2020/README, LICENSE | < 1 КБ | те же |

Других крупных (> 1 МБ) или защищённых файлов нет: коллекций Anki, бэкапов, .apkg, ключей, токенов в
истории не найдено. Самые большие из остального — `data/units.jsonl` и `data/words.csv` (до 0,45 МБ, наши данные).
Сейчас `corpus_raw/` в `.gitignore` и снята с индекса — новые попадания исключены.

Почему не оставлять: 146 МБ в каждой копии репозитория на обоих компьютерах, и тексты TED (CC BY-NC-ND)
лежат на GitHub целиком, а не короткими цитатами.

## Шаги (когда будет «да»)

1. **Остановить автосинхронизацию на ОБОИХ компьютерах** (иначе она запушит старую историю обратно):
   трей → «Выход» в тренере, затем завершить `pythonw` с `tools/autosync.py` (Диспетчер задач) — на
   ноутбуке и на основном компьютере.
2. **Резервная копия** (ноутбук):
   `git clone --mirror https://github.com/IchiMugen/english-trainer.git C:\English\english-trainer-backup.git`
3. **Очистка** инструментом git-filter-repo (официально рекомендуемая замена filter-branch):
   ```
   .venv\Scripts\python.exe -m pip install git-filter-repo
   cd C:\English\Anki Trainer
   git filter-repo --path corpus_raw --invert-paths --force
   git tag -d pre-contract3          (локальный тег указывает на старую историю; поставить заново после)
   ```
4. **Проверка результата:**
   - `git rev-list --objects --all | findstr corpus_raw` — пусто;
   - `git count-objects -vH` — размер упал примерно на 146 МБ;
   - `git log --oneline | find /c /v ""` — число коммитов то же (147+), содержимое рабочих файлов не изменилось
     (`git status` чистый, `python tests\check_authentic.py`, `python tests\check_units.py` проходят).
5. **Отправка:** `git remote add origin https://github.com/IchiMugen/english-trainer.git` (filter-repo удаляет
   remote) → `git push --force origin main`.
6. **Основной компьютер** (`D:\English\Anki Trainer`), автосинхронизация ещё остановлена:
   ```
   git fetch origin
   git status                         (если есть незапушенные правки — сохранить их копией вне репо)
   git reset --hard origin/main
   git reflog expire --expire=now --all && git gc --prune=now --aggressive
   ```
   `corpus_raw\` на основном компьютере не нужен, пока там не запускается сбор корпуса.
7. Запустить автосинхронизацию на обоих компьютерах (вход в Windows или `tools/autosync.py`).
8. **GitHub:** старые коммиты остаются доступными по прямой ссылке на SHA, пока GitHub не соберёт мусор.
   Для полного удаления — запрос в поддержку GitHub (форма «Remove cached views / sensitive data»)
   со списком SHA 4437369, 0a30989.

## Откат

Если что-то пойдёт не так: `git clone C:\English\english-trainer-backup.git` → `git push --mirror --force`
вернёт репозиторий в исходное состояние.

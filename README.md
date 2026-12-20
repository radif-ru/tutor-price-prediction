# tutor-price-prediction

Прогноз стоимости минуты занятия у репетитора по анкете: смесь Ridge на TF-IDF и ансамблей
деревьев на scikit-learn, соревнование Kaggle.

[![CI](https://github.com/radif-ru/tutor-price-prediction/actions/workflows/ci.yml/badge.svg)](https://github.com/radif-ru/tutor-price-prediction/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![pandas](https://img.shields.io/badge/pandas-3.1-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Jupyter](https://img.shields.io/badge/notebook-Jupyter-F37626?logo=jupyter&logoColor=white)](notebooks/tutor_price.ipynb)
[![uv](https://img.shields.io/badge/uv-managed-DE5FE9?logo=uv&logoColor=white)](https://docs.astral.sh/uv/)
[![Ruff](https://img.shields.io/badge/lint-ruff-D7FF64?logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)
[![Kaggle](https://img.shields.io/badge/Kaggle-2nd%20of%206-20BEFF?logo=kaggle&logoColor=white)](#результат)

Проект выполнен в рамках дисциплины «Машинное обучение с учителем» магистерской
программы [«Обработка данных и применение искусственного интеллекта»](https://eis2.mephi.ru/programs/Program/Details/1354)
(направление 01.04.02 «Прикладная математика и информатика»),
[Институт интеллектуальных кибернетических систем](https://icis.mephi.ru/)
[НИЯУ МИФИ](https://mephi.ru/).

## Задача

Соревнование [Price Per Minute: Tutor Edition](https://www.kaggle.com/competitions/price-per-minute-tutor-edition):
по анкете репетитора математики или информатики (рейтинг, отзывы, статус, стаж, образование,
теги подготовки, текст «О себе» и описание опыта) предсказать среднюю стоимость минуты занятия в
рублях. 4 548 анкет в обучении, 1 516 в тесте, метрика — MSE. Оценка — только по лидерборду.

## Результат

| Шаг | MSE на лидерборде |
|-----|-------------------|
| Градиентный бустинг на признаках анкеты, исходная цена | 51,81 |
| Цены < 1 руб./мин восстановлены (× 100) | 45,05 |
| Смесь Ridge на TF-IDF, бустинга, Extra Trees и случайного леса | 40,99 |
| Цена дубликатов анкет из train | 40,74 |
| Цена из текста анкеты, сглаженная цена по вузу и специальности | **40,24** |

13-е место из 70 команд на 20.12.2026 (лидер — 37,28, бейзлайн организаторов — 75,72); на 04.12 с
40,74 было 2-е место из 6. Лидерборд считается по всей тестовой выборке; на out-of-fold итоговая
схема даёт MSE 46,8.

## Принципы реализации

- **Сначала данные.** 10 % цен в train занижены ровно в 100 раз (около 0,1 руб./мин): после
  умножения их распределение совпадает с остальными ценами до квартилей и перцентилей, а по
  анкете эти строки ничем не отличаются — ошибка единиц при сборе. Исправление цели дало больше,
  чем любая модель.
- **Текст — основной сигнал.** Линейная модель на TF-IDF слов и биграмм вместе с признаками
  анкеты обучается на корне из цены (с поправкой на смещение при обратном преобразовании) и
  получает почти половину веса в смеси.
- **Деревья поверх текста.** Градиентный бустинг, Extra Trees и случайный лес получают признаки
  анкеты, out-of-fold предсказания текстовых Ridge-моделей (слова и символьные n-граммы),
  среднюю цену других анкет того же репетитора и сглаженную среднюю цену по вузу и специальности
  (target encoding внутри фолдов: редкие категории тянутся к общей средней).
- **Цена, написанная в анкете.** 3 % репетиторов сами указывают стоимость («1000 руб./60 мин») —
  она разбирается в цену минуты и идёт отдельным признаком.
- **Смешивание без утечек.** Все модели обучаются на одном разбиении на 5 фолдов; веса смеси —
  неотрицательные наименьшие квадраты по out-of-fold предсказаниям, проверены на фолде, не
  участвовавшем в подборе.
- **Дубликаты анкет.** 19 % анкет повторяются (тот же человек и предмет) с той же ценой — для
  них берётся цена из train; правило проверено на out-of-fold.
- **Воспроизводимость.** Сиды зафиксированы, зависимости закреплены в `uv.lock`. Данные
  соревнования в репозиторий не входят (правила Kaggle) — см. [data/README.md](data/README.md).

## Запуск

```bash
uv sync
# train.xlsx и test.xlsx соревнования — в data/ (см. data/README.md)
cd notebooks
uv run jupyter nbconvert --to notebook --execute --inplace tutor_price.ipynb
```

Ноутбук выполняется около девяти минут и пишет посылку в `submissions/submission.csv`.

## Проверки

```bash
uv run ruff check .
uv run ruff format --check .
uv run python -m unittest discover -s tests -t . -v
# с данными в data/ — повторный запуск ноутбука и сверка вывода с сохранённым
RERUN_NOTEBOOKS=1 uv run python -m unittest discover -s tests -t . -v
```

Тесты проверяют, что ноутбук выполнен целиком и по порядку без ошибок, ключевые результаты на
месте, нет локальных путей, скриншот лидерборда вложен, а посылка соответствует формату
соревнования. CI на GitHub Actions выполняет линтер, проверку форматирования и тесты.

## Структура проекта

```text
tutor-price-prediction/
├── notebooks/tutor_price.ipynb   # анализ, признаки, модели, смесь, посылка
├── submissions/submission.csv    # файл, отправленный на Kaggle
├── data/README.md                # как скачать данные соревнования
├── tests/test_notebook.py        # проверки ноутбука и посылки
├── .github/workflows/ci.yml      # ruff и тесты
├── pyproject.toml
└── uv.lock
```

## Автор

[Радиф Илалтдинов](https://radif.ru)

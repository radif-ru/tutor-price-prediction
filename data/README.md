# Данные

Данные соревнования [Price Per Minute: Tutor Edition](https://www.kaggle.com/competitions/price-per-minute-tutor-edition)
распространяются только через Kaggle и в репозиторий не входят (правила соревнования).
После принятия правил скачайте их и положите сюда:

```text
data/
├── train.xlsx
├── test.xlsx
└── sample_submit.csv
```

Через [Kaggle CLI](https://github.com/Kaggle/kaggle-api):

```bash
kaggle competitions download -c price-per-minute-tutor-edition -p data
unzip -o data/price-per-minute-tutor-edition.zip -d data
```

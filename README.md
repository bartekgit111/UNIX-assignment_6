# Auto MPG – fuel efficiency prediction with Git and DVC

**Author:** Bartosz Chudek (327426)

## 1. Project description

A simple machine learning workflow that predicts a car's fuel efficiency (`mpg`, miles per gallon) from its technical data. The task is **regression**. The workflow has three steps: data preprocessing, model training (Random Forest) and evaluation (MAE, RMSE, R²).

The main goal of the project is the correct use of **Git** (code, history, branches, tags) and **DVC** (data, models, pipeline, remote storage), so that every experiment can be restored and reproduced on any machine.

```
UNIX-assignment_6/
├── data/
│   ├── raw/auto_mpg.csv          # dataset (DVC), pointer auto_mpg.csv.dvc (Git)
│   └── processed/                # train.csv, test.csv (pipeline outputs, DVC)
├── models/model.pkl              # trained model (pipeline output, DVC)
├── src/
│   ├── clean_data.py             # creates dataset v2 from v1
│   ├── preprocess.py             # stage "preprocess"
│   └── train.py                  # stage "train"
├── dvc.yaml                      # pipeline definition (Git)
├── dvc.lock                      # exact hashes of the last run (Git)
├── metrics.json                  # evaluation metrics (Git)
├── requirements.txt
├── .gitignore / .dvcignore
└── README.md
```

## 2. Dataset

**Auto MPG** (UCI Machine Learning Repository, CSV version from the public `seaborn-data` repository): 398 cars from 1970–1982.

| Column | Meaning |
|---|---|
| `mpg` | fuel efficiency, **target** |
| `cylinders`, `displacement`, `horsepower`, `weight`, `acceleration` | technical data |
| `model_year` | year of the model (70–82) |
| `origin` | usa / japan / europe |
| `name` | car name (dropped during preprocessing) |

### Dataset versions

| Version | Git tag | Rows | md5 | Size | Description |
|---|---|---|---|---|---|
| v1 | `data-v1` | 398 | `f86b279675faf2df6a6e7d5742f65b28` | 21222 B | original data, 6 cars have no `horsepower` value |
| v2 | `data-v2` | 392 | `86f3c639f88c03c72616360ddb2effb1` | 20940 B | the 6 incomplete cars removed (`src/clean_data.py`) |


Change of the DVC pointer between the versions (`git diff data/raw/auto_mpg.csv.dvc`):

```
-- md5: f86b279675faf2df6a6e7d5742f65b28
-  size: 21222
+- md5: 86f3c639f88c03c72616360ddb2effb1
+  size: 20940
```

Both versions can be restored independently:

```
$ git checkout data-v1 && dvc checkout && wc -l data/raw/auto_mpg.csv
399 data/raw/auto_mpg.csv        # 398 cars + header
$ git checkout main && dvc checkout && wc -l data/raw/auto_mpg.csv
393 data/raw/auto_mpg.csv        # 392 cars + header
```

## 3. Installation

Requirements: Git, Python 3.8+, DVC 3.x with SSH support (`sudo apt install dvc` from the DVC repository, or `pip install "dvc[ssh]"`).

```bash
git clone git@github.com:bartekgit111/UNIX-assignment_6.git
cd UNIX-assignment_6
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 4. Downloading the data

The data is stored in a DVC remote on the faculty server **ssh.mini.pw.edu.pl** (`/home/samba/chudekb/dvc_storage`, readable for other users). The password is never committed; it is stored only locally in `.dvc/config.local`.

To use ssh.mini account:

```bash
dvc remote modify --local storage user <your_login>
dvc remote modify --local storage password <your_password>
dvc pull
```


## 5. Running the DVC pipeline

```bash
dvc repro            # runs only stages whose dependencies changed
dvc dag              # shows the pipeline structure
dvc metrics show     # shows the evaluation metrics
```

Pipeline definition (`dvc.yaml`):

```yaml
stages:
  preprocess:
    cmd: python src/preprocess.py
    deps:
    - data/raw/auto_mpg.csv
    - src/preprocess.py
    outs:
    - data/processed/test.csv
    - data/processed/train.csv
  train:
    cmd: python src/train.py
    deps:
    - data/processed/test.csv
    - data/processed/train.csv
    - src/train.py
    outs:
    - models/model.pkl
    metrics:
    - metrics.json:
        cache: false
```

- **preprocess:** fills missing `horsepower` with the median, drops `name`, one-hot encodes `origin`, splits 80/20 into train/test (`random_state=42`).
- **train:** trains `RandomForestRegressor(n_estimators=200, random_state=42)`, saves the model and `metrics.json` (MAE, RMSE, R²).

Pipeline structure (`dvc dag`):

```
+---------------------------+
| data/raw/auto_mpg.csv.dvc |
+---------------------------+
              *
        +------------+
        | preprocess |
        +------------+
              *
          +-------+
          | train |
          +-------+
```

### Comparison of pipeline executions

| Run | What changed | preprocess | train | MAE | RMSE | R² |
|---|---|---|---|---|---|---|
| 1 | first execution | ran | ran | 1.7228 | 2.3957 | 0.8876 |
| 2 | nothing | skipped | skipped | – | – | – |
| 3 | `src/train.py`: 100 → 200 trees | skipped | ran | 1.6708 | 2.3775 | 0.8893 |

- **Run 1:** both stages ran, because no `dvc.lock` existed yet.
- **Run 2:** `Stage 'preprocess' didn't change, skipping` / `Stage 'train' didn't change, skipping` / `Data and pipelines are up to date.` The hashes of all dependencies matched `dvc.lock`.
- **Run 3:** `dvc status` reported `changed deps: modified: src/train.py`. Only `train` ran; `preprocess` was skipped because its inputs were unchanged.

`dvc metrics diff` (run 1 → run 3):

```
Path          Metric    HEAD    workspace    Change
metrics.json  mae       1.7228  1.6708       -0.052
metrics.json  r2        0.8876  0.8893       0.0017
metrics.json  rmse      2.3957  2.3775       -0.0182
```

## 6. Restoring previous experiment versions

Each experiment is a Git tag. The tag fixes the code, the data pointer and `dvc.lock`; DVC restores the matching data and model.

```bash
git checkout experiment-v1      # or experiment-v2, data-v1, data-v2
dvc pull                        # download the matching data and model
dvc repro --force               # recompute all stages
dvc metrics show
git checkout main               # back to the latest version
dvc checkout
```

## 7. Comparison of experiment results

| Experiment | Dataset | Rows | Train / test | MAE | RMSE | R² |
|---|---|---|---|---|---|---|
| `experiment-v1` | v1 (6 values imputed) | 398 | 318 / 80 | **1.5898** | **2.1786** | **0.9117** |
| `experiment-v2` | v2 (6 rows removed) | 392 | 313 / 79 | 1.6708 | 2.3775 | 0.8893 |

`dvc metrics diff experiment-v1` (on `experiment-v2`):

```
Path          Metric    experiment-v1    workspace    Change
metrics.json  mae       1.5898           1.6708       0.081
metrics.json  r2        0.9117           0.8893       -0.0224
metrics.json  rmse      2.1786           2.3775       0.1989
```

v1 scored slightly better. The two experiments are not evaluated on identical test sets: with 398 vs 392 rows the 80/20 split puts different cars into the test set. The difference is therefore mostly caused by the test set, not by imputation being better than removal. Both models explain about 89–91 % of the variance of fuel efficiency.

## 8. Evidence of successful reproduction

The repository was cloned into a new folder (`~/assignment6_clone`), a fresh virtual environment was created, and both experiments were restored and recomputed with `dvc repro --force`.

**experiment-v1:**

```
$ git checkout experiment-v1
HEAD is now at 56ef329 Experiment v1: pipeline on dataset v1 (398 cars, imputed horsepower)
$ dvc pull
4 files fetched and 4 files added
$ wc -l data/raw/auto_mpg.csv
399 data/raw/auto_mpg.csv
$ dvc repro --force
Running stage 'preprocess':
> python src/preprocess.py
Train rows: 318
Test rows: 80
Running stage 'train':
> python src/train.py
{'mae': 1.5898, 'rmse': 2.1786, 'r2': 0.9117}
```

**experiment-v2:**

```
$ git checkout experiment-v2
HEAD is now at c6debe7 Experiment v2: pipeline on dataset v2 (392 cars, missing rows removed)
$ dvc pull
4 files fetched and 4 files modified
$ wc -l data/raw/auto_mpg.csv
393 data/raw/auto_mpg.csv
$ dvc repro --force
Running stage 'preprocess':
> python src/preprocess.py
Train rows: 313
Test rows: 79
Running stage 'train':
> python src/train.py
{'mae': 1.6708, 'rmse': 2.3775, 'r2': 0.8893}
```

The reproduced metrics are **identical** to the original runs. This is guaranteed by the fixed seed (`random_state=42` for both the split and the model), the versioned data and the pinned package versions in `requirements.txt`.

## 9. How Git and DVC were used

**Git** tracks everything small and textual: the source code (`src/`), `requirements.txt`, `.gitignore`, `.dvcignore`, the DVC configuration (`.dvc/config`), the data pointer (`auto_mpg.csv.dvc`), the pipeline (`dvc.yaml`, `dvc.lock`) and `metrics.json`.

- **Tags** name important states: `data-v1`, `data-v2` (dataset versions) and `experiment-v1`, `experiment-v2` (complete experiments).
- **Branches** follow the main / dev / feature model. Each feature was developed on its own branch, merged into `dev` with `--no-ff` (so every merge is visible) and `dev` was merged into `main`.

```
* c6debe7 (HEAD -> main, tag: experiment-v2) Experiment v2: pipeline on dataset v2 (392 cars)
* 56ef329 (tag: experiment-v1) Experiment v1: pipeline on dataset v1 (398 cars)
*   be84f08 Merge dev into main: DVC pipeline
|\
| *   0e2f613 (dev) Merge feature/dvc-pipeline into dev
| |\
| | * 8ac2d22 (feature/dvc-pipeline) Add joblib to requirements
| | * a62692d Train with 200 trees (n_estimators=200)
| | * ad47f9a Add DVC pipeline: preprocess and train stages
| |/
* | 6c39fcb Merge dev into main: preprocessing and training scripts
|\|
| *   b6385f5 Merge feature/training into dev
| |\
| | * a5f20ef (feature/training) Add training: RandomForest regressor, save model and metrics
| |/
| * 6eb0ddb Merge feature/preprocessing into dev
|/|
| * 48af377 (feature/preprocessing) Add preprocessing: fill missing horsepower, encode origin, split
|/
* 025b6c6 (tag: data-v2) Dataset v2: remove 6 cars with missing horsepower (398 -> 392)
* ea43b70 (tag: data-v1) Add raw Auto MPG dataset (v1, 398 cars, 6 missing horsepower)
* 00719e0 Initialize project structure, DVC and ssh.mini remote
```

**DVC** handles everything large or generated:

- the dataset is tracked with `dvc add`, and Git stores only its hash in `auto_mpg.csv.dvc`;
- the pipeline (`dvc stage add`, `dvc repro`) re-runs only the stages whose inputs changed and records the exact hashes in `dvc.lock`;
- the data, processed files and models are uploaded to the ssh.mini remote with `dvc push` and downloaded with `dvc pull`;
- older versions are restored with `git checkout <tag>` followed by `dvc checkout` or `dvc pull`.

Together, a Git tag plus the DVC remote restore the exact code, data, model and metrics of any experiment on any machine.

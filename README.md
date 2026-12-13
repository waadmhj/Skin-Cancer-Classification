# Skin Cancer Classification on ISIC 2024

Group project, Taibah University (supervisor: Dr. Muhannad Al-Muhaimid).
Goal: find malignant skin lesions among 401,059 lesion images (393 malignant, 1,042 patients) of the ISIC 2024 challenge.
The images are small crops from 3D total-body photographs (not dermoscope images), and they come with measurements made by the camera system.

Main score: **pAUC above 80% true-positive rate** (0.02 = guessing, 0.20 = perfect), the score of the ISIC 2024 challenge.
Everything is split **by patient** (never by image): train / validation / test, plus 5 patient folds inside train.

## Project steps

| Step | Folder / notebook | What it makes |
|---|---|---|
| 1. Data acquisition | `src/data acquisition/data_collection.ipynb`, `data_analysis.ipynb` | download, file checks, EDA figures (`Report/images/ISIC2024_figures`) |
| 2. Preprocessing | `src/data preprocessing/` (`data_preprocessing`, `image_preprocessing`, `data_augmentation`) | cleaning decisions, 224 x 224 images, augmentation |
| 3. Features and split | `src/feature extraction/feature_extraction.ipynb` | 58 table features, the 20 selected, `data/ISIC2024/splits_patient_level.csv` |
| 4. Image features | `src/image features/image_features.ipynb` | measurements and CNN embedding from the pictures, compared with the table features |
| 4b. Improved model | `src/improved model/improved_model.ipynb` | 47 new table features + 35 image measurements, 9 feature sets, 3 models compared; evaluation tables, confusion matrices, ROC / PR (no GPU, test set not used) |
| 5. Model building | `src/model building/` (`model_building`, `XAI`) | LightGBM / XGBoost models, final model in `models/ISIC2024` |
| 6. Testing | `src/testing/` | test results and error analysis |

Run the notebooks in this order. Each one says in its first cell what it needs and what it saves.

## Where the files live

* **GitHub** (this repo): code, small tables, figures, the final model.
* **Google Drive** `MyDrive/HealthData_project/` (same folder names as here): the big files (`*_features.csv`, `image_features.csv.gz`, the cache of the image step). Notebooks download the ISIC images again in every new Colab session.
* Use **the split file in `data/ISIC2024/`** (286,472 / 57,293 / 57,294 images). An older split file on Drive gives different numbers.

## How to run

1. Open the notebook in Google Colab (File > Open notebook > GitHub).
2. Run the cells from the top. Notebooks save their progress, so after a disconnect run them again.
3. `image_features.ipynb` needs a GPU (Runtime > Change runtime type > T4). `improved_model.ipynb` does not, but it needs the file `image_features.csv.gz` that `image_features.ipynb` saves.
4. The packages are listed in `requirements.txt` (Colab already has most of them).

## Current results

* Table-feature model (`models/ISIC2024/final_model_card.json`): LightGBM, 20 features. Validation pAUC 0.169, ROC-AUC 0.958.
* Image features and new table features: `image_features.ipynb` and `improved_model.ipynb`; the tables are in `models/ISIC2024/image_fusion` and `models/ISIC2024/improved_model`. The results are under review by the team.

## Team workflow

Please pull every time you want to make changes so you edit the latest copy of the project, otherwise you work on an old copy and have to repeat your work.
Push your latest copy so we can continue from there, and do not keep your work only on your device.

# What this update changes

Nothing is deleted or moved. Merge only after the team has reviewed the image results.

## New
* `README.md` (project overview, order of notebooks, where files live), `requirements.txt`.
* `src/image features/` : `image_features.ipynb` + Readme. Image measurements and CNN embedding, compared with the table features on the final split. Short text cells; the code is the one that ran on Colab.
* `src/data acquisition/data_collection.ipynb` and `data_analysis.ipynb` : the two empty notebooks, filled from Part 1 of `Copy_of_ISIC2019_2024-2.ipynb`. The 2019 mapping and the "external test" file were dropped (the project uses ISIC 2024 only). Nothing in the later notebooks used them.
* `src/improved model/` : `improved_model.ipynb` + Readme. One clean notebook in paper order: the 35 image measurements joined to the table, two models (58 table + images, 20 table + images), evaluation tables (accuracy, F1, confusion matrix, ROC / PR). Does not use the test set.
* `models/ISIC2024/improved_model/` and `Report/images/ISIC2024_improved_model_figures/` : the result tables and figures of `improved_model.ipynb`. They come from a full run of the notebook on the real data and the report split (not from Colab): run it once on Colab and replace them if a number differs.
* `src/testing/error_analysis.py` : test score with patient-level intervals, missed cancers, per hospital.
* `Report/documents/IV-D_image_features_draft.md` : method text and an empty table for the paper.

## Changed
* `src/feature extraction/feature_extraction.ipynb` : only the paths cell. Tables now go to `data/ISIC2024` and figures to `Report/images/ISIC2024_feature_figures`, where the other notebooks read them.
* `src/data preprocessing/image_preprocessing.ipynb` : one text line in the config cell (`patient_level_splitting` said "Pending"); same line fixed in `work/preprocessing/ISIC2024/final_dataset/preprocessing_config.json`.
* `.gitignore` (big files, `.DS_Store`), `data/readme.md` and the folder Readme files.

## To do by hand later (not in this update)
* Remove the committed `.DS_Store` files: `git rm --cached .DS_Store src/.DS_Store`.
* Move `Copy_of_ISIC2019_2024-2.ipynb` (28 MB) to `archive/`; its Part 1 now lives in `src/data acquisition`.
* `work/isic2024_external_test.csv` is not an external test set (it is a sample of the same ISIC 2024 data) and `work/part1_summary_2024.json` is old; both can go to `archive/`.
* Renad: push the testing notebook and the test predictions.

## Caveats
* `improved_model.ipynb` was run completely on the real table and the report split (about 4 minutes on 2 CPU cores). The image measurements it reads come from the Colab run of `image_features.ipynb`. Run it once on Colab and save it with its outputs.
* `image_features.ipynb` was run on Colab on the final split (the notebook checks it). Numbers from earlier runs on an older split file must not be used in the report.
* The test set was evaluated once for the original model (guard file). If a new model becomes the final model, the test is evaluated once more for it, and the paper must say so.

# data

Small tables used by the notebooks. The big ones stay on Google Drive.

## data/ISIC2024 (on GitHub)
* splits_patient_level.csv: train / validation / test for every image (split by patient) and cv_fold (5 folds inside train). Made by feature_extraction.ipynb. This is the final split: use this file, not an older one from Drive.
* selected_features.json, feature_ranking.csv, features_summary.json: the 20 selected features and how they were chosen (feature_extraction.ipynb).
* dataset_summary.json: counts for the report (data_analysis.ipynb).

## Google Drive only (too big for GitHub)
* train_features.csv, validation_features.csv, test_features.csv (feature_extraction.ipynb).
* image_features.csv.gz: the image measurements of every lesion (image_features.ipynb).
* the ISIC 2024 images: every notebook downloads them again in a new Colab session.

Please make sure you use the latest copy.

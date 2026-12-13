improved_model.ipynb:
	•	Goal: use the images together with the table (CSV)
	•	Table: the 58 project features (or the 20 selected ones)
	•	Images: the 35 image measurements saved by image_features.ipynb
	•	Two models, same classifier and settings, 5-fold CV by patient: Model 1 = 58 table + images, Model 2 = 20 table + images
	•	Results like in a paper: data and split, preprocessing, features, models, paired test, accuracy / sensitivity / specificity / precision / F1 / ROC-AUC / PR-AUC / pAUC with 95% intervals, confusion matrices, ROC and PR curves, other operating points

No GPU needed (about 10 minutes on Colab). Needs image_features.csv.gz (saved by image_features.ipynb in data/ISIC2024) and ISIC_2024_Training_Input.zip in your Drive.
Saves tables to models/ISIC2024/improved_model and figures to Report/images/ISIC2024_improved_model_figures.
The test set is NOT used in this notebook.

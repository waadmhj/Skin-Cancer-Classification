image_features.ipynb:
	•	Image measurements (lesion colour, shape, border, texture, hair) from every picture
	•	CNN embedding (frozen EfficientNet-B0)
	•	Comparison of 8 feature sets with patient-level cross-validation (table features alone, with image features, image features alone)
	•	Validation report and one test evaluation, with 95% intervals

Needs a GPU on Colab. Uses the preprocessing of image_preprocessing.ipynb and the split of data/ISIC2024.
Saves tables to models/ISIC2024/image_fusion and figures to Report/images/ISIC2024_fusion_figures.
The test set is evaluated once per split file (a guard file stops a second run).

# IV.D Image Features (draft, method only)

Status: the numbers are NOT filled in. Run `src/image features/image_features.ipynb` on the final split, let the team review the tables, then fill the places marked [..].

**1) Image preparation.** The images are prepared as in the preprocessing section: a black border is cut only from the images that have one, and every image is resized to 224 x 224 pixels with median-colour padding. No hair removal is applied to the stored images [check against Section III]. The ISIC 2024 images are crops of 3D total-body photographs, not dermoscope images.

**2) Image measurements.** The lesion is found in each picture as the region whose colour differs most from the skin around it (Otsu threshold on the CIELAB colour distance to a ring of skin along the picture border). If hair covers more than 0.5% of the picture, it is first painted over (OpenCV inpainting) so that hair is not counted as lesion. From the lesion region 35 measurements are made (prefix `img_`): size and position, shape (solidity, compactness, eccentricity, asymmetry after a 180 degree turn), colour inside and outside the lesion, colour contrast and variation, difference between the centre and the rim, border sharpness, texture, and the amount of hair. These follow the ABCD rule used by dermatologists. In [..]% of the images no lesion region was found; the measurements of these images are filled with the training median.

**3) CNN embedding.** Each picture is passed through an EfficientNet-B0 pre-trained on ImageNet (timm). The network is not trained further. Its 1,280-number output is reduced to 32 numbers by PCA fitted on training images only (`cnn_pc01` to `cnn_pc32`), keeping [..]% of the variance.

**4) Comparison.** Eight feature sets are compared: the 20 selected table features (A), all 58 table features (B), A or B plus the image measurements (C, E), plus the CNN components (D, F), and the image features alone (G, H). The same model as in Section IV.C is used for all sets (LightGBM with undersampling and 3 bags, 3 seeds). Sets are compared by pAUC in 5-fold cross-validation by patient on the training patients. The chosen set is the one with the best mean pAUC; if several sets are within one standard error of it, the one with the fewest features is taken. The rule is written in the notebook. An earlier exploratory run on a different split file was done before the final run; say this in the paper. The validation set is only reported, and the test set is evaluated once. 95% intervals come from resampling patients 1,000 times.

**TABLE VI (to fill).** Feature sets compared by cross-validated pAUC.

| Set | Features | CV pAUC (mean ± SD) | Validation pAUC |
|---|---|---|---|
| A. 20 selected | 20 | [..] | [..] |
| B. all 58 | 58 | [..] | [..] |
| C. 58 + image measurements | 93 | [..] | [..] |
| D. 58 + image measurements + CNN | 125 | [..] | [..] |
| E. 20 + image measurements | 55 | [..] | [..] |
| F. 20 + image measurements + CNN | 87 | [..] | [..] |
| G. image measurements only | 35 | [..] | [..] |
| H. image measurements + CNN only | 67 | [..] | [..] |

Suggested sentences once the results exist (keep what the numbers support):
* If the interval of the difference includes zero: "Adding image features did not give a measurable gain over the table features (difference [..], 95% CI [..])."
* Images alone: "The image features alone reach pAUC [..] and ROC-AUC [..], so the pictures carry information, but [..]."
* Test: "The test set was used once, after the feature set, the model and the threshold were fixed. It had been looked at once before in the error analysis."

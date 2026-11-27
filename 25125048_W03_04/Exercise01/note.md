# Exercise 01: Introduction to Machine Learning

- **Course:** Introduction to Machine Learning (Kaggle Learn)
- **URL:** https://www.kaggle.com/learn/intro-to-machine-learning
- **Student ID:** 25125048
- **Student Name:** Lý Trần Thái
- **Topic:** Foundational Machine Learning concepts, Decision Trees, Model Validation, and Random Forests

---

## 1. Course Overview & Learning Objectives

The Kaggle *Introduction to Machine Learning* course establishes the fundamental principles of predictive modeling using Python, Pandas, and Scikit-Learn. The course focuses on regression tasks using tabular data (Melbourne Housing dataset), covering:
- How supervised machine learning models identify patterns from historical data.
- Initial exploratory data analysis (EDA) and feature selection.
- Building, training, and predicting with Decision Tree Regressors.
- Quantitative model validation using Mean Absolute Error (MAE) and out-of-sample data.
- Identifying and balancing model underfitting and overfitting.
- Improving prediction accuracy and model stability using ensemble methods (Random Forests).
- Preparing submissions for competitive machine learning on Kaggle.

---

## 2. Lesson-by-Lesson Technical Synthesis

### Lesson 1: How Models Work
Supervised machine learning algorithms build mathematical models based on sample data (known as "training data") to make predictions or decisions without being explicitly programmed with fixed business rules.

- **Decision Trees:** The fundamental building block of tree-based algorithms. A decision tree splits the dataset hierarchically into subsets based on feature values that maximize homogeneity (or minimize variance for regression).
- **Leaf Nodes:** The terminal nodes where no further splits are made; each leaf outputs a single prediction value (e.g., the average house price of samples falling into that leaf).
- **Depth & Granularity:** As depth increases, the tree captures finer patterns, but risks memorizing noise.

```text
               [Rooms <= 2.5]
               /            \
          [Yes]              [No]
         /                      \
  [Price: $650,000]       [Landsize <= 500]
                          /               \
                   [Price: $950,000]   [Price: $1,400,000]
```

### Lesson 2: Basic Data Exploration
Before constructing a model, the structure, dimensions, and statistical distribution of the dataset must be inspected.

- **Pandas Data Exploration:**
  ```python
  import pandas as pd

  # Load dataset
  melbourne_file_path = '../input/melbourne-housing-snapshot/melb_data.csv'
  melbourne_data = pd.read_csv(melbourne_file_path)

  # High-level summary statistics
  print(melbourne_data.describe())
  print(melbourne_data.columns)
  print(melbourne_data.head())
  ```
- **Key Metrics Interpreted:**
  - `count`: Number of non-missing observations per column.
  - `mean` and `std`: Central tendency and dispersion of numerical features.
  - `min`, `25%`, `50%` (median), `75%`, `max`: Five-number summary revealing skewness and outliers.

### Lesson 3: Your First Machine Learning Model
The Scikit-Learn modeling workflow follows a standardized 4-step paradigm:

1. **Select Prediction Target ($y$):** The single dependent variable to predict.
   ```python
   y = melbourne_data.Price
   ```
2. **Select Features ($X$):** The independent variables fed into the model.
   ```python
   melbourne_features = ['Rooms', 'Bathroom', 'Landsize', 'Lattitude', 'Longtitude']
   X = melbourne_data[melbourne_features]
   ```
3. **Scikit-Learn Modeling Pipeline:**
   - **Define:** Specify model class and set random seed for reproducibility (`random_state=1`).
   - **Fit:** Learn mathematical patterns from features $X$ to target $y$.
   - **Predict:** Generate predictions on new or existing feature matrices.
   - **Evaluate:** Compare predictions against true ground truth.

   ```python
   from sklearn.tree import DecisionTreeRegressor

   melbourne_model = DecisionTreeRegressor(random_state=1)
   melbourne_model.fit(X, y)
   predictions = melbourne_model.predict(X.head())
   ```

### Lesson 4: Model Validation
Evaluating a model using the same data it was trained on results in **in-sample bias**. A model that memorizes training samples will report near-zero error on training data but fail dramatically on unseen production data.

- **Train/Validation Split:** Partitioning the dataset into independent training and validation subsets:
  ```python
  from sklearn.model_selection import train_test_split
  from sklearn.metrics import mean_absolute_error

  # Split data into training and validation sets
  train_X, val_X, train_y, val_y = train_test_split(X, y, random_state=1)

  # Fit model on training data only
  melbourne_model = DecisionTreeRegressor(random_state=1)
  melbourne_model.fit(train_X, train_y)

  # Predict and validate on unseen validation data
  val_predictions = melbourne_model.predict(val_X)
  val_mae = mean_absolute_error(val_y, val_predictions)
  print(f"Validation MAE: {val_mae:,.2f}")
  ```
- **Mean Absolute Error (MAE):** Measures average absolute deviation between actual and predicted values:
  $$\text{MAE} = \frac{1}{n}\sum_{i=1}^{n} |y_i - \hat{y}_i|$$
  MAE provides direct interpretability in the original unit of measurement (Australian dollars).

### Lesson 5: Underfitting and Overfitting
The bias-variance tradeoff governs model generalization:
- **Overfitting (High Variance):** The tree has many leaves (high depth). It captures random noise and spurious correlations specific to the training set. Training MAE is tiny, but validation MAE is large.
- **Underfitting (High Bias):** The tree has too few leaves (shallow depth). It fails to capture genuine underlying relationships. Both training and validation MAE are unacceptably high.
- **Optimization Strategy:** Systematically evaluate validation error across different values of `max_leaf_nodes`:

```python
def get_mae(max_leaf_nodes, train_X, val_X, train_y, val_y):
    model = DecisionTreeRegressor(max_leaf_nodes=max_leaf_nodes, random_state=1)
    model.fit(train_X, train_y)
    preds_val = model.predict(val_X)
    return mean_absolute_error(val_y, preds_val)

# Test candidate leaf node sizes
candidate_max_leaf_nodes = [5, 50, 500, 5000]
scores = {leaf_size: get_mae(leaf_size, train_X, val_X, train_y, val_y) for leaf_size in candidate_max_leaf_nodes}
best_tree_size = min(scores, key=scores.get)
print(f"Optimal max_leaf_nodes: {best_tree_size} with MAE: {scores[best_tree_size]:,.2f}")
```

### Lesson 6: Random Forests
Individual decision trees are prone to high variance and sensitivity to training perturbations. **Random Forests** solve this by training an ensemble of de-correlated decision trees:
- Each tree is trained on a bootstrap sample of the dataset.
- At each node split, a random subset of features is evaluated.
- Predictions are aggregated by averaging the outputs of all constituent trees (bagging).

```python
from sklearn.ensemble import RandomForestRegressor

forest_model = RandomForestRegressor(random_state=1)
forest_model.fit(train_X, train_y)
melb_preds = forest_model.predict(val_X)
forest_mae = mean_absolute_error(val_y, melb_preds)
print(f"Random Forest Validation MAE: {forest_mae:,.2f}")
```
*Empirical Result:* The Random Forest substantially reduces validation MAE compared to single decision trees without requiring manual `max_leaf_nodes` tuning.

### Lesson 7: Machine Learning Competitions
Putting the workflow into practice for end-to-end competition delivery:
1. Fit the final tuned model on the entire dataset ($X, y$) to maximize information utilization.
2. Load competition test data (`test.csv`).
3. Handle missing values and extract the identical feature column subset.
4. Output predictions in the required submission schema (`Id`, `SalePrice`) to a CSV file.

```python
# Train final model on all available training data
final_model = RandomForestRegressor(random_state=1)
final_model.fit(X, y)

# Predict on competition test features
test_preds = final_model.predict(test_X)

# Format submission output
output = pd.DataFrame({'Id': test_data.Id, 'SalePrice': test_preds})
output.to_csv('submission.csv', index=False)
```

---

## 3. Completed Exercises & Source Code Artifacts

The following completed Jupyter Notebooks from Kaggle Learn are tracked in this directory:
- `exercise-explore-your-data.ipynb` - Loading, parsing, and summarizing housing data.
- `exercise-your-first-machine-learning-model.ipynb` - Feature selection, model instantiation, fitting, and prediction.
- `exercise-model-validation.ipynb` - Splitting train/validation sets and evaluating MAE.
- `exercise-underfitting-and-overfitting.ipynb` - Hyperparameter search over tree depth / `max_leaf_nodes`.
- `exercise-random-forests.ipynb` - Implementing ensemble Random Forest regressor.
- `exercise-machine-learning-competitions.ipynb` - Generating competition submission file.
- `code.ipynb` - Sandbox experimentation code.

## 4. Proof of Course Completion

The course was completed with 100% progress on all tutorial lessons and coding exercises. The completion confirmation badge is documented in `image.png` within this directory.

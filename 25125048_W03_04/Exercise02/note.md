# Exercise 02: Pandas

- **Course:** Pandas (Kaggle Learn)
- **URL:** https://www.kaggle.com/learn/pandas
- **Student ID:** 25125048
- **Student Name:** Lý Trần Thái
- **Topic:** Data manipulation, indexing, aggregation, data cleaning, and relational joins with Pandas

---

## 1. Course Overview & Learning Objectives

Pandas is the primary data manipulation and analysis library in Python. The Kaggle *Pandas* course provides systematic hands-on training using real-world tabular data (e.g., Wine Magazine reviews, Melbourne Housing data). Key learning objectives include:
- Constructing, reading, and exporting DataFrames and Series.
- Mastering index-based (`iloc`) and label-based (`loc`) selection, slicing, and boolean filtering.
- Calculating summary statistics and applying custom transformations via `map()` and `apply()`.
- Performing multi-key groupings (`groupby`) and multi-column sorting.
- Handling data types (`dtypes`), type conversions (`astype`), and imputing/dropping missing values (`isna`, `fillna`, `dropna`).
- Combining multiple datasets through concatenation (`concat`), joins (`join`), and merges (`merge`).

---

## 2. Lesson-by-Lesson Technical Synthesis

### Lesson 1: Creating, Reading and Writing
The two core data structures in Pandas are the **DataFrame** (2-dimensional labeled data structure with columns of potentially different types) and the **Series** (1-dimensional labeled array).

- **Creating DataFrames and Series:**
  ```python
  import pandas as pd

  # Creating a DataFrame manually
  fruit_sales = pd.DataFrame(
      {'Apples': [35, 41], 'Bananas': [21, 34]},
      index=['2017 Sales', '2018 Sales']
  )

  # Creating a Series manually
  ingredients = pd.Series(
      ['4 cups', '1 cup', '2 large', '1 tsp'],
      index=['Flour', 'Milk', 'Eggs', 'Spam'],
      name='Dinner'
  )
  ```
- **Reading and Writing Data Files:**
  ```python
  # Read CSV specifying an index column
  reviews = pd.read_csv('../input/wine-reviews/winemag-data-130k-v2.csv', index_col=0)

  # Inspect shape and records
  print(reviews.shape)
  print(reviews.head())

  # Export DataFrame to CSV without serializing the default index
  reviews.to_csv('output_reviews.csv', index=False)
  ```

### Lesson 2: Indexing, Selecting & Assigning
Selecting specific rows and columns is foundational to data filtering and feature engineering.

- **Native Access vs Operator Access:**
  - Property access: `reviews.country` (convenient, but fails for column names with spaces or matching Python keywords).
  - Dictionary indexing: `reviews['country']` (robust and universally applicable).
- **Index-Based Selection (`iloc`):**
  Selects data based on numerical positions (0-indexed). Python slice rules apply: **excludes** the endpoint.
  ```python
  # Select the first row
  first_row = reviews.iloc[0]

  # Select first 10 rows and first 2 columns
  subset = reviews.iloc[:10, 0:2]

  # Negative indexing (last 5 rows)
  last_rows = reviews.iloc[-5:]
  ```
- **Label-Based Selection (`loc`):**
  Selects data based on row labels and column names. Slices are **inclusive** of both start and end labels.
  ```python
  # Select first row by index label
  reviews.loc[0, 'country']

  # Select multiple columns for the first 9 labeled entries
  reviews.loc[0:9, ['country', 'variety', 'points']]
  ```
- **Conditional Selection (Boolean Masking):**
  Combining conditions requires bitwise operators: `&` (AND), `|` (OR), `~` (NOT).
  ```python
  # Multi-condition filtering
  top_italian_wines = reviews.loc[
      (reviews.country == 'Italy') & (reviews.points >= 90)
  ]

  # Membership testing with isin()
  oceania_wines = reviews.loc[reviews.country.isin(['Australia', 'New Zealand'])]

  # Filtering non-null values
  price_known = reviews.loc[reviews.price.notnull()]
  ```
- **Assigning Values:**
  ```python
  reviews['critic'] = 'everyone'
  reviews['index_backwards'] = range(len(reviews), 0, -1)
  ```

### Lesson 3: Summary Functions and Maps
- **Summary Statistics:**
  - `reviews.points.describe()`: Generates count, mean, std, min, quartiles, max.
  - `reviews.taster_name.unique()`: Returns array of distinct values.
  - `reviews.country.value_counts()`: Returns frequency distribution of categorical entries.
- **Mapping Functions:**
  - `Series.map(function)`: Transforms every single value in a Series.
    ```python
    review_points_mean = reviews.points.mean()
    reviews.points.map(lambda p: p - review_points_mean)
    ```
  - `DataFrame.apply(function, axis='columns')`: Applies a function row-by-row across the DataFrame.
    ```python
    def remap_points(row):
        row.points = row.points - review_points_mean
        return row

    reviews.apply(remap_points, axis='columns')
    ```
- **Vectorized Operations (Best Practice):**
  Pandas operators are internally vectorized in C/Cython and are orders of magnitude faster than `map()` or `apply()`:
  ```python
  # Vectorized subtraction directly
  centered_points = reviews.points - reviews.points.mean()

  # Vectorized string concatenation
  reviews.country + " - " + reviews.variety
  ```

### Lesson 4: Grouping and Sorting
Analyzing aggregated metrics segmented by category.

- **Groupby Aggregations:**
  ```python
  # Count wines by reviewer
  reviews.groupby('taster_twitter_handle').taster_twitter_handle.count()

  # Best wine per price point
  reviews.groupby('price')['points'].max()

  # Multi-aggregation using agg()
  price_extremes = reviews.groupby('variety').price.agg([min, max, 'mean', 'count'])
  ```
- **Multi-Index Groupings:**
  Grouping by multiple columns produces a MultiIndex DataFrame.
  ```python
  multi_group = reviews.groupby(['country', 'province']).apply(lambda df: df.loc[df.points.idxmax()])

  # Flatten multi-index back to standard columns
  single_index_df = multi_group.reset_index(drop=True)
  ```
- **Sorting Data:**
  ```python
  # Sort by single column descending
  reviews.sort_values(by='price', ascending=False)

  # Sort by multiple columns with mixed orders
  reviews.sort_values(by=['country', 'points'], ascending=[True, False])

  # Sort by index
  reviews.sort_index()
  ```

### Lesson 5: Data Types and Missing Values
Inspecting types and cleaning real-world datasets with missing or malformed data.

- **Inspecting & Converting Data Types:**
  ```python
  # Inspect data types
  print(reviews.dtypes)
  print(reviews.price.dtype)

  # Convert data type
  reviews.points.astype('float64')
  ```
- **Detecting & Imputing Missing Values:**
  - `reviews[reviews.price.isnull()]`: Identify rows missing values.
  - `reviews.region_1.fillna("Unknown")`: Replace missing entries with a sentinel value.
  - `reviews.taster_twitter_handle.replace("@kerinokeefe", "@kerino")`: Value replacement.

### Lesson 6: Renaming and Combining
- **Renaming Columns and Index:**
  ```python
  # Rename columns
  reviews.rename(columns={'points': 'score', 'region_1': 'region'})

  # Rename row index and column axes
  reviews.rename_axis('wines', axis='rows').rename_axis('fields', axis='columns')
  ```
- **Combining Datasets:**
  - `pd.concat([df1, df2])`: Concatenates tables sharing the same schema vertically (or horizontally along `axis=1`).
  - `df1.join(df2, lsuffix='_CAN', rsuffix='_UK')`: Combines DataFrames on their common index.
  - `pd.merge(df1, df2, on='key', how='inner')`: Relational SQL-style join on specified foreign keys.

---

## 3. Completed Exercises & Source Code Artifacts

The following completed Jupyter Notebooks from Kaggle Learn are tracked in this directory:
- `exercise-creating-reading-and-writing.ipynb` - DataFrame/Series creation and file I/O operations.
- `exercise-indexing-selecting-assigning.ipynb` - `iloc`, `loc`, and conditional boolean filtering.
- `exercise-summary-functions-and-maps (1).ipynb` - Statistical aggregations, `map`, `apply`, and vectorization.
- `exercise-grouping-and-sorting.ipynb` - GroupBy operations, multi-aggregations, and sorting.
- `exercise-data-types-and-missing-values.ipynb` - Dtype casting, null handling (`fillna`, `isna`), and replacements.
- `exercise-renaming-and-combining.ipynb` - Column renaming, DataFrame concatenation, and index joins.

## 4. Proof of Course Completion

The course was completed with 100% progress across all lessons and practical exercises. The official completion screenshot is documented in `image.png` within this directory.

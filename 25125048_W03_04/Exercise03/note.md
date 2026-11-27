# Exercise 04: Data Visualization

- **Course:** Data Visualization (Kaggle Learn)
- **URL:** https://www.kaggle.com/learn/data-visualization
- **Student ID:** 25125048
- **Student Name:** Lý Trần Thái
- **Topic:** Exploratory data visualization with Python, Matplotlib, and Seaborn

---

## 1. Course Overview & Learning Objectives

Visualizing data is essential for exploratory data analysis (EDA), uncovering complex relationships, detecting anomalies, and communicating analytical insights. The Kaggle *Data Visualization* course provides end-to-end practical mastery using Python's leading visualization stack: Matplotlib and Seaborn. Core objectives include:
- Establishing a reliable visualization workflow using `seaborn` and `matplotlib.pyplot`.
- Tracking time series, temporal changes, and sequential patterns with Line Charts.
- Comparing discrete quantities and multi-dimensional matrices with Bar Charts and Heatmaps.
- Uncovering continuous relationships, clusters, and regression lines using Scatter Plots.
- Modeling probability distributions via Histograms, KDE plots, and 2D Density estimates.
- Selecting appropriate chart architectures according to data types and applying custom aesthetic themes.
- Completing an independent exploratory visualization final project.

---

## 2. Lesson-by-Lesson Technical Synthesis

### Lesson 1: Hello, Seaborn
Establishing the base environment, importing libraries, configuring figure sizing, and displaying plots.

- **Standard Boilerplate:**
  ```python
  import pandas as pd
  import matplotlib.pyplot as plt
  %matplotlib inline
  import seaborn as sns

  # Load dataset
  fifa_data = pd.read_csv('../input/fifa.csv', index_col="Date", parse_dates=True)

  # Configure figure canvas size
  plt.figure(figsize=(16, 6))

  # Generate plot
  sns.lineplot(data=fifa_data)

  # Title and formatting
  plt.title("FIFA World Rankings Over Time")
  plt.xlabel("Date")
  plt.ylabel("Ranking Score")
  plt.show()
  ```

### Lesson 2: Line Charts
Best suited for visualizing trends over a continuous timeline or sequence.

- **Multiple Trends & Column Subsetting:**
  ```python
  spotify_data = pd.read_csv('../input/spotify.csv', index_col="Date", parse_dates=True)

  plt.figure(figsize=(14, 6))
  plt.title("Daily Global Streams of Selected Tracks (2017-2018)")

  # Plotting multiple specific series on the same axis
  sns.lineplot(data=spotify_data['Shape of You'], label="Shape of You")
  sns.lineplot(data=spotify_data['Despacito'], label="Despacito")

  plt.xlabel("Date")
  plt.ylabel("Global Streams")
  plt.legend()
  ```

### Lesson 3: Bar Charts and Heatmaps
- **Bar Charts:** Comparing numeric values across categorical groups.
  ```python
  flight_data = pd.read_csv('../input/flight_delays.csv', index_col="Month")

  plt.figure(figsize=(10, 6))
  plt.title("Average Arrival Delay for Spirit Airlines Flights, by Month")
  sns.barplot(x=flight_data.index, y=flight_data['NK'])
  plt.ylabel("Arrival delay (in minutes)")
  ```
- **Heatmaps:** Visualizing 2D cross-tabulated data or correlation matrices using color gradients.
  ```python
  plt.figure(figsize=(14, 7))
  plt.title("Average Arrival Delay for Each Airline, by Month")

  # annot=True renders numeric values inside each grid cell
  sns.heatmap(data=flight_data, annot=True, cmap="YlGnBu")
  plt.xlabel("Airline")
  ```

### Lesson 4: Scatter Plots
Investigating relationships, correlations, and clustering between two continuous variables.

- **Basic Scatter Plot:**
  ```python
  insurance_data = pd.read_csv('../input/insurance.csv')

  plt.figure(figsize=(10, 6))
  sns.scatterplot(x=insurance_data['bmi'], y=insurance_data['charges'])
  ```
- **Adding Regression Lines:**
  ```python
  # sns.regplot adds a linear regression trend line with confidence interval
  sns.regplot(x=insurance_data['bmi'], y=insurance_data['charges'])
  ```
- **Color-Coded Scatter Plots with Categories (`hue`):**
  ```python
  # Stratify points by categorical status (smoker vs non-smoker)
  sns.scatterplot(x=insurance_data['bmi'], y=insurance_data['charges'], hue=insurance_data['smoker'])

  # Draw distinct regression lines for each category using lmplot
  sns.lmplot(x="bmi", y="charges", hue="smoker", data=insurance_data)
  ```
- **Categorical Scatter Plot (Swarm Plot):**
  Visualizes categorical distributions without point overlap.
  ```python
  sns.swarmplot(x=insurance_data['smoker'], y=insurance_data['charges'])
  ```

### Lesson 5: Distributions
Visualizing the spread, skewness, modality, and density of numerical data.

- **Histograms:**
  ```python
  iris_data = pd.read_csv('../input/iris.csv', index_col="Id")

  # Histogram for Petal Length
  sns.histplot(iris_data['Petal Length (cm)'])
  ```
- **Kernel Density Estimate (KDE) Plots:**
  Produces a smoothed curve estimating the continuous probability density function.
  ```python
  # Smooth KDE plot with shading
  sns.kdeplot(data=iris_data['Petal Length (cm)'], fill=True)
  ```
- **2D KDE Joint Plot:**
  Displays bivariate density along with univariate marginal distributions.
  ```python
  sns.jointplot(x=iris_data['Petal Length (cm)'], y=iris_data['Sepal Width (cm)'], kind="kde", fill=True)
  ```
- **Color-Coded Distribution Plots:**
  Comparing distributions across classes.
  ```python
  sns.histplot(data=iris_data, x='Petal Length (cm)', hue='Species')
  plt.title("Histogram of Petal Lengths, by Species")
  ```

### Lesson 6: Choosing Plot Types and Custom Styles
A systematic decision matrix for selecting the optimal chart type:

| Goal / Analytical Question | Variable Types | Recommended Chart Type | Seaborn Method |
| :--- | :--- | :--- | :--- |
| **Trends over time / sequence** | Time / Continuous vs Numeric | Line Chart | `sns.lineplot()` |
| **Quantities by category** | Categorical vs Numeric | Bar Chart | `sns.barplot()` |
| **2D matrix / Correlation** | Categorical $\times$ Categorical $\rightarrow$ Numeric | Heatmap | `sns.heatmap(annot=True)` |
| **Relationship between 2 variables** | Numeric vs Numeric | Scatter Plot | `sns.scatterplot()` |
| **Relationship with trend line** | Numeric vs Numeric | Linear Regression Plot | `sns.regplot()` / `sns.lmplot()` |
| **Relationship with categorical split** | Numeric vs Numeric + Categorical | Color-coded Scatter / LM Plot | `sns.scatterplot(hue=...)` |
| **Spread / Shape of 1 variable** | Single Numeric | Histogram / KDE | `sns.histplot()` / `sns.kdeplot()` |
| **Joint distribution of 2 variables** | Numeric vs Numeric | 2D KDE / Hexbin | `sns.jointplot()` |

- **Custom Styles and Aesthetics:**
  Seaborn offers 5 built-in themes: `darkgrid`, `whitegrid`, `dark`, `white`, and `ticks`.
  ```python
  # Set darkgrid aesthetic globally
  sns.set_style("darkgrid")
  ```

### Lesson 7: Final Project
In the final exercise (`exercise-final-project.ipynb`), the complete exploratory workflow was applied to an independent dataset:
1. Sourcing and loading data (`pd.read_csv`).
2. Conducting initial data profiling and determining analytical questions.
3. Constructing multiple distinct chart types (Trends, Comparisons, and Distributions).
4. Extracting data-driven conclusions from visual patterns.

---

## 3. Completed Exercises & Source Code Artifacts

The following completed Jupyter Notebooks from Kaggle Learn are tracked in this directory:
- `exercise-hello-seaborn.ipynb` - Initializing Seaborn, canvas sizing, and basic plotting.
- `exercise-line-charts.ipynb` - Line plots and multi-series trend analysis.
- `exercise-scatter-plots.ipynb` - Scatter plots, linear regression lines (`regplot`), and swarm plots.
- `exercise-distributions.ipynb` - Histograms, KDE plots, and bivariate joint density estimation.
- `exercise-choosing-plot-types-and-custom-styles.ipynb` - Chart selection criteria and Seaborn styles.
- `exercise-final-project.ipynb` - End-to-end independent exploratory data visualization project.

## 4. Proof of Course Completion

The course was completed with 100% progress across all lessons and practical notebooks. The official completion screenshot is documented in `image.png` within this directory.

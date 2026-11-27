## Agenda

1. **What Counts as a Missing Value?**
   * Standard sentinels vs. domain-specific missingness
2. **How `NaN` Behaves**
   * The IEEE 754 float quirk, equality pitfalls, and arithmetic propagation
3. **Mastering `fillna()`**
   * Core parameters, strategies, and directional fills
4. **`drop()` vs. `dropna()`**
   * Structural removal vs. conditional data-cleaning

---

## 1. What Counts as a Missing Value?

### Built-in Missing Identifiers Recognized by `isna()` / `isnull()`

| Sentinel | Origin | Default Column Dtype |
| :--- | :--- | :--- |
| `np.nan` | NumPy / IEEE 754 float | `float64` |
| `None` | Standard Python | `object` (or converted to `NaN` in numeric cols) |
| `pd.NA` | Pandas nullable types | Nullable types (`Int64`, `boolean`, `string`) |
| `pd.NaT` | Pandas datetime/timedelta | `datetime64[ns]` |

---

## What Does *NOT* Count Automatically as Missing?

Pandas detects actual null objects, **not semantic sentinels**:

* Empty strings: `""` or `" "`
* String sentinels: `"NA"`, `"N/A"`, `"null"`, `"Unknown"`
* Sentinel numbers: `-999`, `9999`, `-1`

```python
import pandas as pd
import numpy as np

s = pd.Series(["", "Unknown", -999, np.nan, None])
s.isna()
# Output:
# 0    False  <- empty string
# 1    False  <- text sentinel
# 2    False  <- numeric sentinel
# 3     True  <- NaN
# 4     True  <- None
```

> **Rule:** Clean custom sentinels into true nulls with `df.replace(["Unknown", -999], np.nan)`.

---

## 2. How `NaN` Behaves

### A. It is a Floating-Point Number
* `type(np.nan)` is `float`.
* When an integer column acquires a single `NaN`, NumPy-backed Pandas casts the **entire column to `float64`**:

```python
nums = pd.Series([1, 2, 3])       # dtype: int64
nums.loc[0] = np.nan              # dtype: float64! (1.0, 2.0, 3.0)
```

* **Solution:** Use modern Pandas nullable types:
  ```python
  nums = pd.Series([1, 2, 3], dtype="Int64") # Note the capital 'I'
  nums.loc[0] = np.nan                      # dtype: Int64 (keeps integer representation)
  ```

---

## How `NaN` Behaves: The Equality Pitfall

### B. `NaN != NaN`
Per IEEE 754 specifications, `NaN` represents an undefined numerical result and **never compares equal to anything—even itself**.

```python
np.nan == np.nan     # False
None == None         # True
```

### The Common Bug:
```python
# ❌ INCORRECT (returns an empty Series):
missing_rows = df[df['price'] == np.nan]

# ✅ CORRECT:
missing_rows = df[df['price'].isna()]
```

---

## How `NaN` Behaves: Arithmetic & Aggregations

### C. Arithmetic Operations Propagate `NaN`
Any standard math operator involving `NaN` evaluates to `NaN`:
```python
5 + np.nan    # -> nan
100 * np.nan  # -> nan
```

### D. Summary Functions Skip `NaN` by Default
Pandas aggregation functions ignore missing entries (`skipna=True` default):
```python
s = pd.Series([10, 20, np.nan])

s.sum()   # -> 30.0  (skips NaN)
s.mean()  # -> 15.0  (divided by 2, not 3)
```

---

## 3. `fillna()`: Key Arguments

```python
df.fillna(value=None, *, method=None, axis=None, inplace=False, limit=None)
```

### Key Parameters:

* `value`:
  * Scalar: `df.fillna(0)`
  * Dictionary (column-specific): `df.fillna({'age': df['age'].median(), 'city': 'Unknown'})`
* `limit`: Maximum consecutive missing values to fill.
* `inplace`: If `True`, mutates original object (recommended to avoid; use assignment instead).
* `axis`: `0` (index) or `1` (columns).

---

## Directional Fills: Modern Best Practices

Older code uses `method='ffill'` or `method='bfill'`. Modern Pandas uses explicit methods:

### `df.ffill()` (Forward-fill)
* Propagates the last valid observation forward until the next valid observation is found.
* Great for: Time series, ticker feeds, sensor logs.

### `df.bfill()` (Backward-fill)
* Propagates the next valid observation backward.

```python
prices = pd.Series([100, np.nan, np.nan, 105])

prices.ffill()  # -> [100, 100, 100, 105]
prices.bfill()  # -> [100, 105, 105, 105]
```

---

## 4. `drop()` vs. `dropna()`

| Feature | `df.drop()` | `df.dropna()` |
| :--- | :--- | :--- |
| **Purpose** | Deletes rows/columns by **explicit labels** | Deletes rows/columns based on **null presence** |
| **Criterion** | Index label or column name | Value inspection (`isna()`) |
| **Common Use** | Dropping unneeded features or metadata | Data cleaning / filtering incomplete records |
| **Example** | `df.drop(columns=['id', 'temp_col'])` | `df.dropna(subset=['target_variable'])` |

---

## Deep Dive: `dropna()` Arguments

```python
df.dropna(axis=0, how='any', thresh=None, subset=None, ignore_index=False)
```

* **`axis`**:
  * `axis=0` (default): Drop rows.
  * `axis=1`: Drop entire columns containing nulls.
* **`how`**:
  * `'any'` (default): Drop if *any* value is `NaN`.
  * `'all'`: Drop only if *all* values are `NaN`.
* **`thresh=n`**: Keep only rows/cols with at least $n$ **non-null** values.
* **`subset`**: Limit search to specific columns/rows (e.g., `subset=['email', 'phone']`).

---

## Common Scenarios in Practice

### Scenario 1: Critical Feature Cleansing
```python
# Drop rows only if target label or critical keys are missing
clean_df = df.dropna(subset=['target_price', 'user_id'])
```

### Scenario 2: Scrubbing Empty Records / Sparse Columns
```python
# Drop columns that have fewer than 70% valid entries
min_valid = int(len(df) * 0.70)
clean_df = df.dropna(axis=1, thresh=min_valid)
```

### Scenario 3: Explicit Structural Drops
```python
# Drop explicit metadata column names
clean_df = df.drop(columns=['raw_payload', 'session_id'])
```

---

## Summary Cheat Sheet

1. **Detection:** Always check nulls with `df.isna()` or `df.isnull()`—never use `== np.nan`.
2. **Type Awareness:** Standard NumPy missing values force integers into `float64`; use nullable `Int64` if integers must remain intact.
3. **Sanitization:** String placeholders (`"Unknown"`, `""`) must be mapped to `np.nan` before calling `isna()` or `dropna()`.
4. **Tool Separation:**
   * Use **`drop()`** when you know the *names* of rows/columns to remove.
   * Use **`dropna()`** when you want to remove records based on *missing contents*.
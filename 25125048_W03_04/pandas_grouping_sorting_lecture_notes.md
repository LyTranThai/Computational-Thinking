# Lecture Notes: Pandas Grouping and Sorting

## 1. Grouping: The Split-Apply-Combine Paradigm

Grouping partitions data into subsets based on keys, computes operations per subset, and recombines the results.

### Core Signature
```python
df.groupby(
    by=None, 
    as_index=True, 
    sort=True, 
    dropna=True, 
    observed=False
)
```

### Key Parameters
* `by`: Target column name, list of columns, or mapping/function.
* `as_index=True` (default): Grouping keys become the row index.
* `as_index=False`: Keeps grouping keys as regular columns (SQL-style flat output).
* `sort=True` (default): Automatically sorts group keys. Setting `sort=False` yields performance gains on large datasets.
* `dropna=True` (default): Drops rows where group keys are `NaN`. Set to `False` to treat `NaN` as an independent group.

---

## 2. Group Operations: Reduction, Aggregation, and Transformation

### A. Direct Reductions (Single Metric)
Optimized C/Cython execution paths:
```python
df.groupby('country')['price'].mean()
df.groupby('country')['points'].max()
```

> **Trap: `size()` vs. `count()`**
> * `.size()`: Returns total row count per group (including `NaN` values).
> * `.count()`: Returns count of non-null values only.

### B. Multi-Metric Aggregation (`.agg()`)
Applies multiple operations across one or multiple columns:
```python
# Multiple metrics on one column
df.groupby('country')['price'].agg(['min', 'max', 'mean', 'count'])

# Target-specific mappings
df.groupby('country').agg({
    'price': ['min', 'max'],
    'points': 'mean'
})
```


### C. Group-Level Filtering (`.filter()`)
Keeps or discards entire groups based on a collective boolean condition:
```python
# Keep only rows belonging to countries with 100 or more records
df_filtered = df.groupby('country').filter(lambda g: len(g) >= 100)
```

---

## 3. Sorting Mechanics

### A. Sorting by Column Values (`.sort_values()`)
```python
df.sort_values(
    by, 
    ascending=True, 
    na_position='last', 
    ignore_index=False, 
    key=None
)
```

* `by`: Single column name or list of column names.
* `ascending`: Accepts a boolean or list of booleans to mix sort directions:
  ```python
  # Sort 'points' descending, tie-break with 'price' ascending
  df.sort_values(by=['points', 'price'], ascending=[False, True])
  ```
* `na_position`: `'last'` (default) or `'first'`. Controls where `NaN` values are placed.
* `key`: Optional callable applied to data before sorting (e.g., `key=lambda col: col.str.lower()`).
* `ignore_index=True`: Drops the original index and renumbers from `0` to $N-1$.

### B. Sorting by Index (`.sort_index()`)
Sorts row labels or column headers rather than column data values:
```python
# Sort row index
df.sort_index(ascending=True)

# Sort column names alphabetically
df.sort_index(axis=1)

# Sort specific levels of a MultiIndex
df_multi.sort_index(level=['country', 'province'])
```

---

## 4. Key Takeaways & Best Practices

1. **Avoid unnecessary `.reset_index()`:** Prefer `df.groupby('country', as_index=False).mean()` over chaining `.reset_index()`.
2. **Speed optimization:** Use `sort=False` inside `.groupby()` if output ordering does not matter.
3. **Shape guarantee:**
   * `.agg()` produces an aggregated summary (1 row per group).
   * `.transform()` maintains the exact input row count (1 row per original observation).
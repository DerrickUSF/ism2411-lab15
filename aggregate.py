from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import StrMethodFormatter

root = Path(__file__).resolve().parent
charts = root / 'charts'
charts.mkdir(exist_ok=True)
df = pd.read_csv(root / 'data' / 'clean_sales.csv')

# Q1: Which region generates the most revenue?
# Missing region values are excluded from regional summaries.
region = df.groupby('region')['revenue'].sum().reset_index().sort_values('revenue', ascending=False)
print(region)
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(region['region'], region['revenue'])
ax.set(title='Total revenue by region', xlabel='Region', ylabel='Revenue ($)')
ax.yaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
fig.tight_layout()
fig.savefig(charts / 'q1_revenue_by_region.png', dpi=150)
plt.close(fig)
print(f"Top region: {region.iloc[0]['region']} with ${region.iloc[0]['revenue']:,.2f}")

# Q2: Which month generates the most revenue?
# Rows with missing dates cannot be assigned to a month.
df['month'] = pd.to_datetime(df['order_date'], errors='coerce').dt.month
monthly = df.groupby('month')['revenue'].sum().reindex(range(1, 13), fill_value=0)
fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(monthly.index, monthly.values, marker='o')
ax.set(title='Monthly revenue trend', xlabel='Month', ylabel='Revenue ($)', xticks=range(1, 13))
ax.yaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
fig.tight_layout()
fig.savefig(charts / 'q2_monthly_trend.png', dpi=150)
plt.close(fig)
print(f'Peak month: {monthly.idxmax()}, ${monthly.max():,.2f}, {(monthly.max()/monthly.mean()-1)*100:.2f}% above monthly average')

# Q3: How are individual transaction revenues distributed?
# Each row is treated as one transaction, consistent with the lab's revenue histogram.
# Negative revenue is retained because it represents returns.
fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(df['revenue'], bins=20, edgecolor='white')
ax.set(title='Order size distribution', xlabel='Transaction revenue ($)', ylabel='Number of records')
fig.tight_layout()
fig.savefig(charts / 'q3_order_distribution.png', dpi=150)
plt.close(fig)
print(f"Median: ${df['revenue'].median():,.2f}; mean: ${df['revenue'].mean():,.2f}")
print('The distribution is right-skewed; the median better represents a typical transaction.')

# Q4: Which product categories generate the most revenue?
# A horizontal bar chart makes category names and revenue rankings easy to compare.
category = df.groupby('product_category')['revenue'].sum().sort_values()
fig, ax = plt.subplots(figsize=(9, 5))
ax.barh(category.index, category.values)
ax.set(title='Revenue by product category', xlabel='Revenue ($)', ylabel='Product category')
ax.xaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
fig.tight_layout()
fig.savefig(charts / 'q4_custom.png', dpi=150)
plt.close(fig)
print(category)

# Exercise 5: Replace Q1 with a Seaborn equivalent.
# Seaborn lets me specify column names directly and provides convenient styling.
fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=region, x='region', y='revenue', ax=ax, color='steelblue')
ax.set(title='Total revenue by region (Seaborn)', xlabel='Region', ylabel='Revenue ($)')
ax.yaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
fig.tight_layout()
fig.savefig(charts / 'q1_revenue_by_region.png', dpi=150)
plt.close(fig)

# Exercise 6: Multiple aggregations in one call.
summary = df.groupby('region').agg(total_revenue=('revenue', 'sum'), order_count=('order_id', 'count'))
summary['average_order_value'] = summary['total_revenue'] / summary['order_count']
print(summary.round(2))
# South has the most orders (1,465); North has the highest average order value ($454.00).
# Exercise 7: Section comments above each chart describe its business question.

# 1. The region and category bar charts make rankings easy to see, and the
# monthly line chart shows the peak clearly. The histogram has a long tail;
# I would add a median marker to make the typical order easier to identify.
# 2. South generated $605,454.95, about 28.61% above the average of the four
# known regions. December generated $199,684.11, 26.48% above the monthly
# average. The median order was $144.99 compared with a mean of $409.32,
# indicating that large transactions pull the mean upward.
# 3. One challenging part of this workflow is deciding how to handle missing
# dates and regions so that the summaries remain accurate. 
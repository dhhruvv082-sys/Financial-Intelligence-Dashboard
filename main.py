from matplotlib.pylab import shape
import pandas as pd
import matplotlib.pyplot as plt


df = pd.read_csv("data/transactions.csv")



print("\n show the first 5 rows")
print(df.head())

print("\n show the last 5 rows")
print(df.tail())

print("\n show the shape")
print(df.shape)

print("\n show the info")
print(df.info())

print("\n show the describe")
print(df.describe())


#  calculate Total Income
income = df[df['type'] == 'Income']['amount'].sum()

#calculate Total Expense
expense = df[df['type'] == 'Expense']['amount'].sum()

# calculate Total Balance
balance = income - expense

# calculate savings percentage
savings_rate = (balance/income)*100 

print('\n Total income: ', income)
print('\n Total expense: ', expense)
print("\n Total balance: ", balance)
print("\n savings percentage:", round(savings_rate, 2), "%")

# slect only expenses
expenses = df[df["type"] == "Expense"]

# calculate total expenses by category
category_expenses = expenses.groupby('category')['amount'].sum().sort_values(ascending=False)

# sort from hightest to lowest
category_expenses = category_expenses.sort_values(ascending=False)

print("\n--- Expenses by Category ---")
print(category_expenses)


# convert date column into datetime fromat
df['date']= pd.to_datetime(df["date"])

#Extract month from date 
df['month'] = df['date'].dt.to_period('M')

#Group data by month and transaction type
monthly_summary=df.pivot_table(
    index='month',
    columns='type',
    values='amount',
    aggfunc='sum',
    fill_value=0
)

#calculate monthly balance
monthly_summary['Balance']=(
    monthly_summary['Income'] - 
    monthly_summary['Expense']
)

print("\n--- Monthly Financial Summary ---")
print(monthly_summary)



#month with hightest expenses
hightest_expense_month = monthly_summary['Expense'].idxmax()

#month with lowest expenses
lowest_expense_month = monthly_summary['Expense'].idxmin()

#category with hightest spending
hightest_spending_category = category_expenses.idxmax()

print("\n---Financial Insights ---")
print("Month with highest expenses:", hightest_expense_month)
print("Month with lowest expenses:", lowest_expense_month)
print("Category with highest spending:", hightest_spending_category)




# chart for monthly Income vs Expense

months = monthly_summary.index.astype(str)

plt.figure(figsize=(10, 5))
plt.plot(
    months,
    monthly_summary['Income'],
    marker='o',
    label='Income',
)

plt.plot(
    months,
    monthly_summary['Expense'],
    marker='o',
    label='Expense'
)

plt.title ("monthly Income vs Expenses")
plt.xlabel('month')
plt.ylabel('Amount (INR)')

plt.legend()
plt.grid(True)

plt.tight_layout()
plt.show()


#chart for Expenses by Category

plt.figure(figsize=(10,6))

category_expenses.sort_values(ascending=False).plot(kind='barh')

plt.title('Expenses by Category')
plt.xlabel('Amount (INR)')
plt.ylabel('Category')

plt.grid(axis='x')
plt.tight_layout()

plt.show()


#chart for Expenses Distribution 

plt.figure(figsize=(8,8))

plt.pie(
    category_expenses,
    labels=category_expenses.index,
    autopct='%1.1f%%',
    startangle=140
)

plt.title('Expenses Distribution by Category')
plt.tight_layout()
plt.show()


# chart for monthly savings / Balance
plt.figure(figsize=(10,5))

plt.bar(
    monthly_summary.index.astype(str),
    monthly_summary['Balance'],
)

plt.title('Monthly Savings / Balance')
plt.xlabel('Month')
plt.ylabel('Balance (INR)')

plt.grid(axis='y')
plt.tight_layout()
plt.show()

print("\n--- Financial Dashboard ---")
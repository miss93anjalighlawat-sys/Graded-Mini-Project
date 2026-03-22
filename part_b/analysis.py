# -----------------------------------------------
# Retail Transaction Insights
# Part B - IIT Madras Pravartak Mini Project
# Author: Anjali Singh
# -----------------------------------------------

import pandas as pd
import matplotlib
matplotlib.use('Agg')          # non-interactive backend — no GUI window
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Create plots directory if it doesn't exist
if not os.path.exists('plots'):
    os.makedirs('plots')
# Load and prepare the dataset
def load_data(file_path):
    """ Load the dataset from a CSV file and return a DataFrame df."""
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.")
        return None
    try:
        df = pd.read_csv(file_path)

        # Convert date column to datetime format
        df['Date']=pd.to_datetime(df['Date'])

        # Extract useful time features
        df['Year'] = df['Date'].dt.year
        df['Month'] = df['Date'].dt.month
        df['Day'] = df['Date'].dt.day
        df['DaysOfWeek'] = df['Date'].dt.day_name()
        df['Hour'] = df['Date'].dt.hour
        df['IsWeekend'] = df['DaysOfWeek'].isin(['Saturday', 'Sunday'])
        df['IsHoliday'] = df['Date'].isin(['2021-01-01', '2021-12-25', '2021-11-25']) # Example holidays
        df['Second'] = df['Date'].dt.second
        df['Minute'] = df['Date'].dt.minute
        df['Season'] = df['Month'].apply(lambda x: 'Winter' if x in [12, 1, 2] else ('Spring' if x in [3, 4, 5] else ('Summer' if x in [6, 7, 8] else 'Fall')))

        # Promotion column has some missing values, we can fill them with 'No Promotion' for analysis purposes
        df['Promotion'] = df['Promotion'].fillna('No Promotion')

        print("Data loaded successfully.")
        print(f"Shape: {df.shape})")
        print(f"Total Rows: {len(df)}")
        print(f"Total Columns: {len(df.columns)}")
        print(f"Columns: {df.columns.tolist()}")
        print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return None
    
# Basic Exploration
def basic_analysis(df):
    """ Perform basic analysis and print insights."""
    if df is None:
        print("No data to analyze.")
        return
    print("\nBasic Analysis:")
    # Find how many total transactions are there?
    print(f"Total Transactions: {len(df)}")
    # Find how many unique customers are there?
    print(f"Unique Customers: {df['Customer_Name'].nunique()}")
    # Find top 5 most common products sold across all transactions
    # Product column stores lists as text like "['Milk', 'Bread']"
    # we need to split them and count each product individually
    all_products = df['Product'].str.strip("[]").str.replace("'", "").str.split(", ").explode().str.strip()
    top_products = all_products.value_counts().head(5)
    print("\n Top 5 Most with there order count:")
    for product, count in top_products.items():
        print(f"{product:<25}: {count} orders")

    # City having the highest number of transactions, I am assuming it we  have to provide for 5 top cities but we can easily change it to 1 if needed
    top_cities = df['City'].value_counts().head(5)
    print("\n Top 5 Cities with their transaction count:")
    for city, count in top_cities.items():
        print(f"{city:<25}: {count} transactions")

# Customer Behaviour Analysis Module
def customer_behavior_analysis(df):
    """ Analyze customer behavior and print insights."""
    if df is None:
        print("No data to analyze.")
        return
    print("\nCustomer Behavior Analysis:")
    # Find which customer categories spend the most on average
    avg_spend_by_category = df.groupby('Customer_Category')['Total_Cost'].mean().sort_values(ascending=False)
    print("\n Average Spend by Customer Category:")
    for category, avg_spend in avg_spend_by_category.items():
        print(f"{category:<25}: INR{avg_spend:.2f}")

    # Find which customer categories prefer specific payment methods
    payment_method_by_category = df.groupby('Customer_Category')['Payment_Method'].value_counts().unstack(fill_value=0)
    print("\n Payment Method Preference by Customer Category:")
    for category, row in payment_method_by_category.iterrows():
        print(f"{category:<25}:")
        for payment_method, count in row.items():
            print(f"  {payment_method}: {count}")
    
    # Find the average number of items bought per transaction per store type
    avg_items_by_store_type = df.groupby('Store_Type')['Total_Items'].mean()
    print("\n Average Number of Items per Transaction by Store Type:")
    for store_type, avg_items in avg_items_by_store_type.items():
        print(f"{store_type:<25}: {avg_items:.2f}")

#Promotion & Discount Impact
def promotion_impact_analysis(df):
    """ Analyze the impact of promotions and discounts on sales."""
    if df is None:
        print("No data to analyze.")
        return
    print("\nPromotion & Discount Impact Analysis:")
    # Find What is the average cost of transactions where a discount was applied vs not applied?
    avg_amount_with_discount = df[df['Discount_Applied'] == True]['Total_Cost'].mean()
    avg_amount_without_discount = df[df['Discount_Applied'] == False]['Total_Cost'].mean()
    print(f"\n Average Transaction Amount with Discount Applied: INR {avg_amount_with_discount:.2f}")
    print(f" Average Transaction Amount without Discount:      INR {avg_amount_without_discount:.2f}")

    #Compare the average number of items purchased for different promotion types
    avg_items_by_promotion = df.groupby('Promotion')['Total_Items'].mean()
    print("\n Average Number of Items Purchased by Promotion Type:")
    for promotion, avg_items in avg_items_by_promotion.items():
        print(f"{promotion:<25}: {avg_items:.2f}")
    
    # Find which promotion type seems to be most effective in terms of increasing total cost
    avg_total_by_promotion = df.groupby('Promotion')['Total_Cost'].mean().sort_values(ascending=False)
    print("\n Average Total Amount by Promotion Type:")
    for promotion, avg_total in avg_total_by_promotion.items():
        print(f"{promotion:<25}: INR {avg_total:.2f}")

# Seasonality Trends
def seasonality_trends_analysis(df):
    """ Analyze seasonality trends in sales."""
    if df is None:
        print("No data to analyze.")
        return
    print("\nSeasonality Trends Analysis:")
    # Find which season have the highest sales
    avg_sales_by_season = df.groupby('Season')['Total_Cost'].mean().sort_values(ascending=False)
    print("\n Average Sales by Season:")
    for season, avg_sales in avg_sales_by_season.items():
        print(f"{season}: INR {avg_sales:.2f}")
    
    #Are there seasonal preferences for certain store types or product categories
    avg_sales_by_store_type_season = df.groupby(['Season', 'Store_Type'])['Total_Cost'].mean().unstack(fill_value=0)
    print("\n Average Sales by Store Type and Season:")
    for season, row in avg_sales_by_store_type_season.iterrows():
        print(f"{season}:")
        for store_type, avg_sales in row.items():
            print(f"  {store_type}: INR {avg_sales:.2f}")
    # avg_sales_by_product_category_season = df.groupby(['Season', 'ProductCategory'])['TotalAmount'].mean().unstack(fill_value=0)
    
    # print("\n Average Sales by Product Category and Season:")
    # for season, row in avg_sales_by_product_category_season.iterrows():
    #     print(f"{season}:")
    #     for category, avg_sales in row.items():
    #         print(f"  {category}: INR {avg_sales:.2f}")

    # Create a plot showing average spending per season
    avg_sales_by_season.plot(kind='bar', title='Average Sales by Season')
    plt.xlabel('Season')
    plt.ylabel('Average Sales')
    plt.tight_layout()
    plt.savefig('plots/avg_sales_by_season.png', dpi=150)
    plt.close()


# Visualisation Dashboard
def create_visualization_dashboard(df):
    """ Create a visualization dashboard to present key insights."""
    if df is None:
        print("No data to visualize.")
        return
    print("\nCreating Visualization Dashboard...")

    sns.set_theme(style='darkgrid', palette='deep')

    # Plot 1: Bar plot of the number of transactions per city
    plt.figure(figsize=(12, 7))
    transactions_by_city = df.groupby('City').size().sort_values(ascending=False)
    ax1 = sns.barplot(x=transactions_by_city.index, y=transactions_by_city.values, hue=transactions_by_city.index, palette='viridis', dodge=False, legend=False)
    plt.title('Number of Transactions by City')
    plt.xlabel('City')
    plt.ylabel('Number of Transactions')
    plt.xticks(rotation=45, ha='right')
    for p in ax1.patches:
        ax1.annotate(f"{int(p.get_height()):,}",
                     (p.get_x() + p.get_width() / 2., p.get_height()),
                     ha='center', va='bottom', fontsize=9, color='black', rotation=0)
    plt.tight_layout()
    plt.savefig('plots/transactions_by_city.png', dpi=150)
    plt.close()

    # Plot 2: Payment method distribution using donut chart
    plt.figure(figsize=(8, 8))
    payment_method_counts = df['Payment_Method'].value_counts()
    colors = sns.color_palette('pastel', len(payment_method_counts))
    wedges, texts, autotexts = plt.pie(payment_method_counts, labels=payment_method_counts.index, autopct='%1.1f%%', startangle=140, colors=colors, textprops={'color':'black'})
    centre_circle = plt.Circle((0, 0), 0.60, fc='white')
    plt.gca().add_artist(centre_circle)
    plt.title('Payment Method Distribution')
    plt.tight_layout()
    plt.savefig('plots/payment_method_distribution.png', dpi=150)
    plt.close()

    # Plot 3: Line chart of monthly revenue trends (grouped by year if applicable)
    monthly_revenue = df.groupby(['Year', 'Month'])['Total_Cost'].sum().unstack(level=0)
    plt.figure(figsize=(12, 7))
    sns.lineplot(data=monthly_revenue, markers=True, dashes=False)
    plt.title('Monthly Revenue Trends')
    plt.xlabel('Month')
    plt.ylabel('Total Revenue')
    plt.xticks(range(0, 12), range(1, 13))
    plt.legend(title='Year')
    plt.tight_layout()
    plt.savefig('plots/monthly_revenue_trends.png', dpi=150)
    plt.close()

    # Plot 4: Stacked bar showing revenue by season and customer category
    revenue_by_season_category = df.groupby(['Season', 'Customer_Category'])['Total_Cost'].sum().unstack(fill_value=0)
    plt.figure(figsize=(12, 7))
    revenue_by_season_category.plot(kind='bar', stacked=True, colormap='tab20')
    plt.title('Revenue by Season and Customer Category')
    plt.xlabel('Season')
    plt.ylabel('Total Revenue')
    plt.xticks(rotation=0)
    plt.legend(title='Customer Category', bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig('plots/revenue_by_season_category.png', dpi=150)
    plt.close()

    # Optional: relationship map with a smaller swapped sample to keep speed manageable
    sample_df = df.sample(n=min(3000, len(df)), random_state=1)
    pair_vars = ['Total_Cost', 'Total_Items', 'Month', 'Hour']
    if all(col in sample_df.columns for col in pair_vars):
        sns.pairplot(sample_df[pair_vars], diag_kind='kde', corner=True)
        plt.suptitle('Pair Plot: Total Cost vs Items vs Time', y=1.02)
        plt.tight_layout()
        plt.savefig('plots/pairplot_numeric_features.png', dpi=150)
        plt.close()
    plt.close()



if __name__ == "__main__":
    file_path = 'part_b/Retail_Transactions_Dataset.csv'
    df = load_data(file_path)
    if df is not None:
        basic_analysis(df)
        customer_behavior_analysis(df)
        promotion_impact_analysis(df)
        seasonality_trends_analysis(df)
        create_visualization_dashboard(df)

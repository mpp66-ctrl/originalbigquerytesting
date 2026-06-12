import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Users\munni\Downloads\steady-beaker-499323-u9-9d7ca93a37df.json"

from google.cloud import bigquery
client = bigquery.Client()

print("Pulling NYC Taxi data from BigQuery...")

query = """
SELECT 
  EXTRACT(HOUR FROM pickup_datetime) AS hour,
  EXTRACT(MONTH FROM pickup_datetime) AS month,
  payment_type,
  fare_amount,
  tip_amount,
  trip_distance,
  total_amount
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2022`
WHERE fare_amount > 0 AND trip_distance > 0
LIMIT 50000
"""

df = client.query(query).to_dataframe()
print(f"Loaded {len(df)} rows")
df.to_csv("nyc_taxi_data.csv", index=False)

payment_labels = {1: 'Credit Card', 2: 'Cash', 3: 'No Charge', 4: 'Dispute', 5: 'Unknown'}

fig = plt.figure(figsize=(18, 14))
fig.suptitle('NYC Taxi Trips Analysis Dashboard 2022', fontsize=18, fontweight='bold')
gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.35)

ax1 = fig.add_subplot(gs[0, 0])
hourly = df.groupby('hour')['fare_amount'].mean()
ax1.bar(hourly.index, hourly.values, color='steelblue', edgecolor='black')
ax1.set_title('Average Fare by Hour of Day', fontsize=12, fontweight='bold')
ax1.set_xlabel('Hour')
ax1.set_ylabel('Average Fare ($)')
ax1.grid(True, alpha=0.3, axis='y')

ax2 = fig.add_subplot(gs[0, 1])
monthly = df.groupby('month').size()
months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
ax2.bar(monthly.index, monthly.values, color='green', edgecolor='black')
ax2.set_title('Total Trips by Month', fontsize=12, fontweight='bold')
ax2.set_xlabel('Month')
ax2.set_ylabel('Number of Trips')
ax2.set_xticks(range(1, 13))
ax2.set_xticklabels(months, rotation=45)
ax2.grid(True, alpha=0.3, axis='y')

ax3 = fig.add_subplot(gs[1, 0])
payment_counts = df['payment_type'].value_counts()
payment_counts.index = [payment_labels.get(i, str(i)) for i in payment_counts.index]
ax3.pie(payment_counts.values, labels=payment_counts.index, autopct='%1.1f%%',
        colors=['#2196F3','#4CAF50','#FF9800','#9C27B0','#F44336'])
ax3.set_title('Payment Type Distribution', fontsize=12, fontweight='bold')

ax4 = fig.add_subplot(gs[1, 1])
sample = df[df['trip_distance'] < 30].sample(min(2000, len(df)))
ax4.scatter(sample['trip_distance'], sample['fare_amount'],
            alpha=0.3, color='coral', s=10)
ax4.set_title('Fare Amount vs Trip Distance', fontsize=12, fontweight='bold')
ax4.set_xlabel('Trip Distance (miles)')
ax4.set_ylabel('Fare Amount ($)')
ax4.grid(True, alpha=0.3)

plt.savefig('nyc_taxi_dashboard.png', dpi=150, bbox_inches='tight')
plt.close()
print("Dashboard saved!")

fig2, axes = plt.subplots(1, 2, figsize=(16, 6))
fig2.suptitle('NYC Taxi - Tips Analysis', fontsize=16, fontweight='bold')

avg_tip_hour = df.groupby('hour')['tip_amount'].mean()
axes[0].plot(avg_tip_hour.index, avg_tip_hour.values,
             color='orange', marker='o', linewidth=2)
axes[0].set_title('Average Tip by Hour', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Hour of Day')
axes[0].set_ylabel('Average Tip ($)')
axes[0].grid(True, alpha=0.3)

avg_tip_payment = df.groupby('payment_type')['tip_amount'].mean()
avg_tip_payment.index = [payment_labels.get(i, str(i)) for i in avg_tip_payment.index]
axes[1].bar(avg_tip_payment.index, avg_tip_payment.values, color='teal', edgecolor='black')
axes[1].set_title('Average Tip by Payment Type', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Payment Type')
axes[1].set_ylabel('Average Tip ($)')
axes[1].tick_params(axis='x', rotation=30)

plt.tight_layout()
plt.savefig('nyc_taxi_tips_analysis.png', dpi=150, bbox_inches='tight')
plt.close()
print("Tips analysis saved!")

print("\nAll done!")
print("- nyc_taxi_dashboard.png")
print("- nyc_taxi_tips_analysis.png")
print("- nyc_taxi_data.csv")
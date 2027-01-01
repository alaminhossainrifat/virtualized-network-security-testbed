import pandas as pd
from sklearn.ensemble import IsolationForest


data = pd.read_csv("ping_dataset.csv")

model = IsolationForest(contamination=0.1)
model.fit(data[['Time_Interval_Seconds']])


data['anomaly'] = model.predict(data[['Time_Interval_Seconds']])

anomalies = data[data['anomaly'] == -1]
print("--- Anomalous Traffic Detected ---")
print(anomalies)

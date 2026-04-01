import pandas as pd
from layer2_merchant.lifecycle_tagger import tag_lifecycle
from layer2_merchant.rfm_engine import compute_rfm
from layer2_merchant.churn_predictor import predict_churn_risk
from layer2_merchant.segment_strategy import assign_segment_strategy

df = pd.read_csv('data/consumers.csv')
df = tag_lifecycle(df)
df = compute_rfm(df)
df = predict_churn_risk(df)
df = assign_segment_strategy(df)

print('生命周期分布:')
print(df['lifecycle_stage'].value_counts())
print()
print('RFM分层分布:')
print(df['rfm_segment'].value_counts())
print()
print('策略字段检查:')
print(df[['name', 'rfm_segment', 'touch_channel', 'offer', 'timing']].head(10))

import pandas as pd
from layer2_merchant.lifecycle_tagger import tag_lifecycle

df = pd.read_csv('data/consumers.csv')
df = tag_lifecycle(df)

stage_order = ['新客', '成长', '活跃', '沉默', '流失预警', '已流失']
stage_counts = df['lifecycle_stage'].value_counts()

print('漏斗数据:')
for stage in stage_order:
    count = int(stage_counts.get(stage, 0))
    print(f'  {stage}: {count}')

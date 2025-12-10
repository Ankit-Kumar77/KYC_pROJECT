import pandas as pd

# Read the Excel file
df = pd.read_excel('Digital KYC_Reduce Drop-Off_Lift Conversion.xlsx', header=0)

# Set proper headers
df.columns = df.iloc[0]
df = df[1:].reset_index(drop=True)

print('Columns:', df.columns.tolist())
print('\nShape:', df.shape)
print('\nFirst 15 rows:')
print(df.head(15))
print('\n\nUnique values per column:')
for col in df.columns:
    print(f'{col}: {df[col].nunique()} unique values')

print('\n\nValue counts for key columns:')
print('\nStage Name:')
print(df['Stage Name'].value_counts())
print('\nAttempt Count:')
print(df['Attempt Count'].value_counts())
print('\nError:')
print(df['Error'].value_counts())
print('\n\nStatistics:')
print('\nFailure Percentage - Mean:', df['Failure Percentage'].astype(float).mean())
print('Time Taken - Mean:', df['Time Taken (in seconds)'].astype(float).mean())
print('Time Taken - Max:', df['Time Taken (in seconds)'].astype(float).max())

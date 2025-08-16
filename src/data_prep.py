import pandas as pd

def load_data(path_or_buffer):
    df = pd.read_csv(path_or_buffer, parse_dates=['Date'])
    df = df.sort_values(['Store', 'Date']).reset_index(drop=True)
    if 'Sales' not in df.columns:
        raise ValueError("CSV must contain 'Sales' column")
    if 'Store' not in df.columns:
        raise ValueError("CSV must contain 'Store' column")
    if 'Date' not in df.columns:
        raise ValueError("CSV must contain 'Date' column")
    return df

def aggregate_daily(df):
    daily = (df.groupby(['Store','Date'])['Sales']
               .sum()
               .reset_index())
    return daily

def fill_dates(daily_df):
    stores = daily_df['Store'].unique()
    out = []
    for s in stores:
        d = (daily_df.loc[daily_df['Store']==s, ['Date','Sales']]
                     .set_index('Date')
                     .sort_index())
        idx = pd.date_range(d.index.min(), d.index.max(), freq='D')
        d = d.reindex(idx)
        d.index.name = 'Date'
        d['Sales'] = d['Sales'].fillna(0)
        d['Store'] = s
        out.append(d.reset_index().rename(columns={'index':'Date'}))
    return pd.concat(out, ignore_index=True)

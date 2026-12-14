import pandas as pd 

def load_data(file_path = 'data/OnlineRetail.csv'):
    return pd.read_csv(file_path, encoding='latin-1')

def summary():
    data = load_data()
    return data.describe()

def get_columns():
    data = load_data()
    return data.columns.tolist()

def get_data_types():
    data = load_data()
    return data.dtypes.tolist()

def get_missing_values():
    data = load_data()
    return {column: int(count) for column, count in data.isnull().sum().items()}

def get_top_products():
    data = load_data()
    result =  data.groupby('Description')['Quantity'].sum().sort_values(ascending=False).head(10).to_dict()
    return result

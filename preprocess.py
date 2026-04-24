import pandas as pd
import re
import os

def clean_text(text):
    if pd.isna(text):
        return ""

    text = str(text)

    # Lowercase
    text = text.lower()

    # Remove unwanted characters (BUT KEEP IMPORTANT ONES)
    text = re.sub(r'[^\w\s.,&()-]', '', text)

    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()

    return text


def preprocess_data(file_path):
    # Load file safely
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    # -----------------------------
    # 1. Remove duplicate rows
    # -----------------------------
    df = df.drop_duplicates()

    # -----------------------------
    # 2. Handle missing values
    # -----------------------------
    df = df.fillna("Not Available")

    # -----------------------------
    # 3. Clean column names
    # -----------------------------
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

    # -----------------------------
    # 4. Clean text columns ONLY
    # -----------------------------
    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].apply(clean_text)

    # -----------------------------
    # 5. REMOVE EMPTY ROWS PROPERLY
    # -----------------------------
    df = df[df.apply(lambda row: any(str(cell).strip() != "" for cell in row), axis=1)]

    # -----------------------------
    # 6. Reset index
    # -----------------------------
    df = df.reset_index(drop=True)

    # -----------------------------
    # 7. Save cleaned file
    # -----------------------------
    output_path = os.path.join("cleaned", "cleaned_data.csv")
    df.to_csv(output_path, index=False)

    return output_path

def advanced_clean(file_path_or_df, options):
    if isinstance(file_path_or_df, str):
        if file_path_or_df.endswith('.csv'):
            df = pd.read_csv(file_path_or_df)
        else:
            df = pd.read_excel(file_path_or_df)
    else:
        df = file_path_or_df

    # Customizable options
    if options.get('remove_duplicates', 'on') == 'on':
        df = df.drop_duplicates()

    if options.get('handle_missing') == 'drop':
        df = df.dropna()
    elif options.get('handle_missing') == 'fill_mean':
        for col in df.select_dtypes(include=[float, int]).columns:
            df[col] = df[col].fillna(df[col].mean())
    elif options.get('handle_missing') == 'fill_median':
        for col in df.select_dtypes(include=[float, int]).columns:
            df[col] = df[col].fillna(df[col].median())
    else:
        df = df.fillna("Not Available")

    if options.get('clean_column_names', 'on') == 'on':
        df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

    if options.get('clean_text', 'on') == 'on':
        for col in df.select_dtypes(include='object').columns:
            df[col] = df[col].apply(clean_text)

    if options.get('remove_empty_rows', 'on') == 'on':
        df = df[df.apply(lambda row: any(str(cell).strip() != "" for cell in row), axis=1)]

    if options.get('outlier_removal') == 'on':
        for col in df.select_dtypes(include=[float, int]).columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            df = df[~((df[col] < (Q1 - 1.5 * IQR)) | (df[col] > (Q3 + 1.5 * IQR)))]

    df = df.reset_index(drop=True)

    if isinstance(file_path_or_df, str):
        output_path = os.path.join("cleaned", "cleaned_data.csv")
        df.to_csv(output_path, index=False)
        return output_path
    else:
        return df
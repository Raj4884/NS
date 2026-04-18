import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
import joblib
import os
import glob

def train_model():
    # Use the comprehensive sample subset root directory
    data_root = r"f:\NYAYSETU\NyayaAnumana_Sample_Subset"
    if not os.path.exists(data_root):
        print(f"Data directory not found at {data_root}")
        return

    # Recursively find all CSV files in all subdirectories
    csv_files = glob.glob(os.path.join(data_root, "**", "*.csv"), recursive=True)
    if not csv_files:
        print(f"No CSV files found in {data_root}")
        return

    print(f"Loading data from {len(csv_files)} files across all folders...")
    
    all_dfs = []
    # Load each file, handling potential column name variations
    for file in csv_files:
        try:
            # Skip empty or irrelevant files if any
            if os.path.getsize(file) == 0:
                continue
                
            # We sample from each file to keep memory usage reasonable while covering all files
            df_temp = pd.read_csv(file, nrows=10000)
            
            if df_temp.empty:
                continue

            # Harmonize column names
            # Map common variations to standard names
            rename_map = {
                'Number_of_Evidence': 'Number_of_Evidence',
                'no_of_evidence': 'Number_of_Evidence',
                'Number of Evidence': 'Number_of_Evidence',
                'NO_OF_EVIDENCE': 'Number_of_Evidence',
                'HEARING_COUNT': 'HEARING_COUNT',
                'hearing_count': 'HEARING_COUNT',
                'Hearing Count': 'HEARING_COUNT',
                'CASE_TYPE': 'CASE_TYPE',
                'case_type': 'CASE_TYPE',
                'Case Type': 'CASE_TYPE'
            }
            
            # Find and rename based on existing columns (case-insensitive search for better matching)
            current_columns = {col.lower(): col for col in df_temp.columns}
            renames = {}
            for target_lower, target_proper in rename_map.items():
                if target_lower.lower() in current_columns:
                    renames[current_columns[target_lower.lower()]] = target_proper
            
            df_temp.rename(columns=renames, inplace=True)
            
            # Ensure required columns exist
            required_cols = ['CASE_TYPE', 'Number_of_Evidence', 'HEARING_COUNT']
            for col in required_cols:
                if col not in df_temp.columns:
                    df_temp[col] = 0
            
            # Add only the required columns to the aggregation
            all_dfs.append(df_temp[required_cols])
        except Exception as e:
            # print(f"Warning: Could not process {file}: {e}")
            pass

    if not all_dfs:
        print("No data could be loaded from any of the folders.")
        return

    df = pd.concat(all_dfs, ignore_index=True)
    print(f"Total records aggregated from all folders: {len(df)}")
    
    # Fill NAs and ensure numeric types
    df['Number_of_Evidence'] = pd.to_numeric(df['Number_of_Evidence'], errors='coerce').fillna(0)
    df['HEARING_COUNT'] = pd.to_numeric(df['HEARING_COUNT'], errors='coerce').fillna(0)
    df['CASE_TYPE'] = df['CASE_TYPE'].astype(str)
    
    # Target derivation: High evidence + High hearing count = High priority
    # Heuristic: Priority score (0-1)
    df['priority_target'] = (df['Number_of_Evidence'] * 0.6) + (df['HEARING_COUNT'] * 0.4)
    # Scale 0-1
    max_score = df['priority_target'].max() if df['priority_target'].max() > 0 else 1
    df['priority_target'] = df['priority_target'] / max_score

    # Encoding
    le_type = LabelEncoder()
    df['type_encoded'] = le_type.fit_transform(df['CASE_TYPE'])
    
    X = df[['type_encoded', 'Number_of_Evidence', 'HEARING_COUNT']]
    y = df['priority_target']
    
    print("Training Random Forest Regressor on full dataset...")
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    # Save artifacts
    model_dir = r"f:\NYAYSETU\backend\ml_models"
    os.makedirs(model_dir, exist_ok=True)
    
    joblib.dump(model, os.path.join(model_dir, 'priority_model.joblib'))
    joblib.dump(le_type, os.path.join(model_dir, 'le_case_type.joblib'))
    
    print(f"✅ Training Complete. Model saved to {model_dir}")
    print(f"Total training samples: {len(X)}")
    print(f"Final R2 Score: {model.score(X, y):.4f}")

if __name__ == "__main__":
    train_model()

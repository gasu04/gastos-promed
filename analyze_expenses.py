#!/usr/bin/env python3
"""
Expense Analysis Script for Promed
Analyzes gastos-promed.csv file and generates reports for Personal and otros expenses
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

def load_and_clean_data(file_path):
    """Load CSV file and perform basic data cleaning"""
    try:
        # Load the CSV file
        df = pd.read_csv(file_path)
        
        # Print basic info about the dataset
        print(f"Dataset loaded successfully with {len(df)} rows and {len(df.columns)} columns")
        print(f"Columns: {list(df.columns)}")
        
        # Convert ano and mes to numeric if they're not already
        df['ano'] = pd.to_numeric(df['ano'], errors='coerce')
        df['mes'] = pd.to_numeric(df['mes'], errors='coerce')
        df['Monto Total'] = pd.to_numeric(df['Monto Total'], errors='coerce')
        
        # Remove rows with missing critical data
        initial_rows = len(df)
        df = df.dropna(subset=['ano', 'mes', 'Monto Total', 'grupo_cuenta'])
        print(f"Removed {initial_rows - len(df)} rows with missing critical data")
        
        # Clean string columns
        string_cols = ['grupo_cuenta', 'no_cia', 'centro de costos', 'descri', 'und_neg']
        for col in string_cols:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
        
        return df
    
    except FileNotFoundError:
        print(f"Error: File {file_path} not found!")
        return None
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def split_datasets(df):
    """Split data into Personal and otros datasets"""
    personal_df = df[df['grupo_cuenta'] == 'Gastos de Personal'].copy()
    otros_df = df[df['grupo_cuenta'] != 'Gastos de Personal'].copy()
    
    print(f"Personal dataset: {len(personal_df)} rows")
    print(f"Otros dataset: {len(otros_df)} rows")
    
    return personal_df, otros_df

def process_dataset(df, dataset_name):
    """Process dataset to create expense-generator and calculate top 30%"""
    # Filter for first 7 months
    df_filtered = df[df['mes'] <= 7].copy()
    print(f"\n{dataset_name} dataset after filtering (mes <= 7): {len(df_filtered)} rows")
    
    if len(df_filtered) == 0:
        print(f"Warning: No data found for {dataset_name} after filtering")
        return pd.DataFrame()
    
    # Create expense-generator key
    df_filtered['expense-generator'] = (
        df_filtered['no_cia'].astype(str) + '_' + 
        df_filtered['centro de costos'].astype(str) + '_' + 
        df_filtered['descri'].astype(str)
    )
    
    # Group by expense-generator and sum Monto Total
    grouped = df_filtered.groupby(['expense-generator', 'no_cia', 'und_neg']).agg({
        'Monto Total': 'sum'
    }).reset_index()
    
    grouped.rename(columns={'Monto Total': 'sum_monto_total'}, inplace=True)
    
    # Sort by sum_monto_total in descending order
    grouped = grouped.sort_values('sum_monto_total', ascending=False)
    
    # Calculate top 30%
    top_30_count = max(1, int(len(grouped) * 0.3))
    top_30_df = grouped.head(top_30_count)
    
    print(f"{dataset_name} - Total expense-generators: {len(grouped)}")
    print(f"{dataset_name} - Top 30% count: {top_30_count}")
    print(f"{dataset_name} - Top 30% total amount: ${top_30_df['sum_monto_total'].sum():,.2f}")
    
    return top_30_df

def generate_summary_stats(df, dataset_name):
    """Generate and print summary statistics"""
    print(f"\n--- {dataset_name} Summary Statistics ---")
    if len(df) > 0:
        print(f"Total records: {len(df)}")
        print(f"Total amount: ${df['sum_monto_total'].sum():,.2f}")
        print(f"Average amount: ${df['sum_monto_total'].mean():,.2f}")
        print(f"Median amount: ${df['sum_monto_total'].median():,.2f}")
        print(f"Min amount: ${df['sum_monto_total'].min():,.2f}")
        print(f"Max amount: ${df['sum_monto_total'].max():,.2f}")
        
        # Top 5 expense generators
        print(f"\nTop 5 expense-generators in {dataset_name}:")
        for i, row in df.head(5).iterrows():
            print(f"  {i+1}. {row['expense-generator'][:50]}... : ${row['sum_monto_total']:,.2f}")
    else:
        print("No data available for summary")

def save_report(df, filename, dataset_name):
    """Save dataframe to CSV with proper formatting"""
    try:
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"\n{dataset_name} report saved to: {filename}")
        return True
    except Exception as e:
        print(f"Error saving {dataset_name} report: {e}")
        return False

def main():
    """Main function to execute the expense analysis"""
    print("=== Expense Analysis for Promed ===")
    print(f"Analysis started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # File path
    csv_file_path = "gastos-promed.csv"
    
    # Check if file exists
    if not os.path.exists(csv_file_path):
        print(f"Error: {csv_file_path} not found in current directory")
        print("Please ensure the CSV file is in the same directory as this script")
        return
    
    # Load and clean data
    df = load_and_clean_data(csv_file_path)
    if df is None:
        return
    
    # Split datasets
    personal_df, otros_df = split_datasets(df)
    
    # Process otros dataset
    print("\n" + "="*50)
    print("PROCESSING OTROS DATASET")
    print("="*50)
    otros_top30 = process_dataset(otros_df, "Otros")
    
    # Process personal dataset
    print("\n" + "="*50)
    print("PROCESSING PERSONAL DATASET")
    print("="*50)
    personal_top30 = process_dataset(personal_df, "Personal")
    
    # Generate summary statistics
    generate_summary_stats(otros_top30, "Otros")
    generate_summary_stats(personal_top30, "Personal")
    
    # Save reports
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    if len(otros_top30) > 0:
        otros_filename = f"otros_top30_expenses_{timestamp}.csv"
        save_report(otros_top30, otros_filename, "Otros")
    
    if len(personal_top30) > 0:
        personal_filename = f"personal_top30_expenses_{timestamp}.csv"
        save_report(personal_top30, personal_filename, "Personal")
    
    print(f"\n=== Analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===")

if __name__ == "__main__":
    main()
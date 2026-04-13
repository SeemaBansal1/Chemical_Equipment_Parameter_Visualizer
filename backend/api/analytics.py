"""
Analytics module for processing CSV data using Pandas.
"""

import pandas as pd
from io import StringIO


def process_csv(file) -> dict:
    """
    Process a CSV file and return analytics.
    
    Args:
        file: An uploaded file object or file path
        
    Returns:
        dict with keys:
            - data: List of equipment records
            - stats: Average flowrate, pressure, temperature
            - type_distribution: Count per equipment type
            - record_count: Total number of records
    """
    # Read CSV file
    if hasattr(file, 'read'):
        content = file.read()
        if isinstance(content, bytes):
            content = content.decode('utf-8')
        df = pd.read_csv(StringIO(content))
    else:
        df = pd.read_csv(file)
    
    # Normalize column names (handle various formats)
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    
    # Expected columns mapping
    column_mapping = {
        'equipment_name': ['equipment_name', 'equipment', 'name'],
        'type': ['type', 'equipment_type'],
        'flowrate': ['flowrate', 'flow_rate', 'flow'],
        'pressure': ['pressure', 'pres'],
        'temperature': ['temperature', 'temp'],
    }
    
    # Rename columns to standard format
    for standard_name, possible_names in column_mapping.items():
        for col in df.columns:
            if col in possible_names:
                df = df.rename(columns={col: standard_name})
                break
    
    # Validate required columns exist
    required = ['equipment_name', 'type', 'flowrate', 'pressure', 'temperature']
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    
    # Convert numeric columns
    for col in ['flowrate', 'pressure', 'temperature']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Calculate statistics
    stats = {
        'avg_flowrate': round(df['flowrate'].mean(), 2),
        'avg_pressure': round(df['pressure'].mean(), 2),
        'avg_temperature': round(df['temperature'].mean(), 2),
    }
    
    # Calculate type distribution
    type_distribution = df['type'].value_counts().to_dict()
    
    # Convert data to list of dicts
    data = df[required].to_dict('records')
    
    return {
        'data': data,
        'stats': stats,
        'type_distribution': type_distribution,
        'record_count': len(data),
    }

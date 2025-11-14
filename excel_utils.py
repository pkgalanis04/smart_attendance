"""
Excel Utilities Module

This module provides functions for reading and writing Excel files
for the attendance system.
"""

import pandas as pd
from pathlib import Path
from datetime import datetime


def ensure_attendance_file():
    """
    Ensure the attendance Excel file exists with proper structure.
    
    Returns:
        Path: Path to the attendance file
    """
    attendance_file = Path("data/attendance.xlsx")
    attendance_file.parent.mkdir(parents=True, exist_ok=True)
    
    if not attendance_file.exists():
        # Create empty DataFrame with required columns
        df = pd.DataFrame(columns=["name", "date", "time"])
        df.to_excel(attendance_file, index=False)
        print(f"Created new attendance file: {attendance_file}")
    
    return attendance_file


def read_attendance():
    """
    Read the attendance Excel file.
    
    Returns:
        pd.DataFrame: DataFrame containing attendance records
    
    Raises:
        FileNotFoundError: If the file doesn't exist and can't be created
    """
    attendance_file = ensure_attendance_file()
    
    try:
        df = pd.read_excel(attendance_file)
        return df
    except Exception as e:
        raise FileNotFoundError(f"Error reading attendance file: {e}")


def write_attendance(df):
    """
    Write attendance DataFrame to Excel file.
    
    Args:
        df (pd.DataFrame): DataFrame to write
    """
    attendance_file = ensure_attendance_file()
    
    try:
        df.to_excel(attendance_file, index=False)
    except Exception as e:
        raise IOError(f"Error writing attendance file: {e}")


def add_attendance_entry(name, date=None, time=None):
    """
    Add a new attendance entry to the Excel file.
    
    Args:
        name (str): Name of the person
        date (str, optional): Date in YYYY-MM-DD format. Defaults to today.
        time (str, optional): Time in HH:MM:SS format. Defaults to current time.
    
    Returns:
        bool: True if entry was added, False if duplicate
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    if time is None:
        time = datetime.now().strftime("%H:%M:%S")
    
    # Read existing attendance
    df = read_attendance()
    
    # Create new entry
    new_entry = pd.DataFrame({
        "name": [name],
        "date": [date],
        "time": [time]
    })
    
    # Append new entry
    df = pd.concat([df, new_entry], ignore_index=True)
    
    # Write back to file
    write_attendance(df)
    
    return True


def check_duplicate_entry(name, time_window_minutes=5):
    """
    Check if an entry for this person exists within the time window.
    
    Args:
        name (str): Name of the person
        time_window_minutes (int): Time window in minutes (default: 5)
    
    Returns:
        bool: True if duplicate exists, False otherwise
    """
    try:
        df = read_attendance()
        if df.empty:
            return False
        
        # Filter entries for this person
        person_entries = df[df["name"] == name].copy()
        if person_entries.empty:
            return False
        
        # Get current datetime
        now = datetime.now()
        
        # Check each entry
        for _, row in person_entries.iterrows():
            try:
                entry_datetime = datetime.strptime(
                    f"{row['date']} {row['time']}", 
                    "%Y-%m-%d %H:%M:%S"
                )
                time_diff = (now - entry_datetime).total_seconds() / 60
                
                if time_diff < time_window_minutes:
                    return True
            except Exception:
                continue
        
        return False
    except Exception as e:
        print(f"Error checking duplicate: {e}")
        return False


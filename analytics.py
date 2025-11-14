"""
Analytics Script

This script reads attendance data and generates analytics reports
including statistics and visualizations.
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime
import excel_utils


def load_attendance_data():
    """
    Load attendance data from Excel file.
    
    Returns:
        pd.DataFrame: Attendance DataFrame
    """
    try:
        df = excel_utils.read_attendance()
        if df.empty:
            raise ValueError("Attendance file is empty. No data to analyze.")
        return df
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Attendance file not found: {e}")


def compute_attendance_stats(df):
    """
    Compute attendance statistics per person.
    
    Args:
        df (pd.DataFrame): Attendance DataFrame
    
    Returns:
        pd.DataFrame: Statistics DataFrame
    """
    # Convert date and time columns to datetime
    df['datetime'] = pd.to_datetime(df['date'].astype(str) + ' ' + df['time'].astype(str))
    
    stats = []
    
    for name in df['name'].unique():
        person_df = df[df['name'] == name].copy()
        
        # Total days present
        total_days = person_df['date'].nunique()
        
        # Total entries
        total_entries = len(person_df)
        
        # Calculate total days in dataset
        all_dates = df['date'].unique()
        total_days_in_dataset = len(all_dates)
        
        # Attendance rate
        attendance_rate = (total_days / total_days_in_dataset * 100) if total_days_in_dataset > 0 else 0
        
        # Earliest and latest check-in times
        earliest = person_df['datetime'].min()
        latest = person_df['datetime'].max()
        earliest_time = earliest.strftime("%H:%M:%S") if pd.notna(earliest) else "N/A"
        latest_time = latest.strftime("%H:%M:%S") if pd.notna(latest) else "N/A"
        
        stats.append({
            'name': name,
            'total_days_present': total_days,
            'total_entries': total_entries,
            'attendance_rate_%': round(attendance_rate, 2),
            'earliest_check_in': earliest_time,
            'latest_check_in': latest_time
        })
    
    return pd.DataFrame(stats)


def compute_daily_attendance(df):
    """
    Compute unique attendance count per day.
    
    Args:
        df (pd.DataFrame): Attendance DataFrame
    
    Returns:
        pd.DataFrame: Daily attendance DataFrame
    """
    daily_attendance = df.groupby('date')['name'].nunique().reset_index()
    daily_attendance.columns = ['date', 'unique_attendees']
    daily_attendance = daily_attendance.sort_values('date')
    return daily_attendance


def create_plots(df, stats_df, daily_df, output_dir):
    """
    Create visualization plots.
    
    Args:
        df (pd.DataFrame): Original attendance DataFrame
        stats_df (pd.DataFrame): Statistics DataFrame
        daily_df (pd.DataFrame): Daily attendance DataFrame
        output_dir (Path): Directory to save plots
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Plot 1: Attendance per person (bar chart)
    plt.figure(figsize=(10, 6))
    plt.bar(stats_df['name'], stats_df['total_days_present'], color='steelblue')
    plt.xlabel('Person', fontsize=12)
    plt.ylabel('Total Days Present', fontsize=12)
    plt.title('Attendance per Person', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / 'attendance_per_person.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Plot 2: Attendance over time (line chart)
    if len(daily_df) > 0:
        daily_df['date'] = pd.to_datetime(daily_df['date'])
        daily_df = daily_df.sort_values('date')
        
        plt.figure(figsize=(12, 6))
        plt.plot(daily_df['date'], daily_df['unique_attendees'], 
                marker='o', linewidth=2, markersize=6, color='green')
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Number of Attendees', fontsize=12)
        plt.title('Daily Attendance Over Time', fontsize=14, fontweight='bold')
        plt.grid(alpha=0.3)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(output_dir / 'attendance_over_time.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    print(f"Plots saved to {output_dir}")


def generate_analytics_report():
    """
    Generate comprehensive analytics report and save to Excel.
    """
    print("=" * 50)
    print("Generating Analytics Report")
    print("=" * 50)
    
    try:
        # Load data
        df = load_attendance_data()
        print(f"Loaded {len(df)} attendance records")
        
        # Compute statistics
        stats_df = compute_attendance_stats(df)
        daily_df = compute_daily_attendance(df)
        
        # Create output directory
        output_dir = Path("data")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save to Excel with multiple sheets
        report_file = output_dir / "analytics_report.xlsx"
        
        with pd.ExcelWriter(report_file, engine='openpyxl') as writer:
            # Sheet 1: Summary Statistics
            stats_df.to_excel(writer, sheet_name='Summary Statistics', index=False)
            
            # Sheet 2: Daily Attendance
            daily_df.to_excel(writer, sheet_name='Daily Attendance', index=False)
            
            # Sheet 3: Raw Data (optional)
            df.to_excel(writer, sheet_name='Raw Attendance Data', index=False)
        
        print(f"\n✓ Analytics report saved to {report_file}")
        
        # Create plots
        create_plots(df, stats_df, daily_df, output_dir)
        
        # Print summary
        print("\n" + "=" * 50)
        print("Summary Statistics")
        print("=" * 50)
        print(stats_df.to_string(index=False))
        print("\n" + "=" * 50)
        print("Daily Attendance (first 10 days)")
        print("=" * 50)
        print(daily_df.head(10).to_string(index=False))
        
    except FileNotFoundError as e:
        print(f"\n✗ Error: {e}")
    except ValueError as e:
        print(f"\n✗ Error: {e}")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")


if __name__ == "__main__":
    generate_analytics_report()


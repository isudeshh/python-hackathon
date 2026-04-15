import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import random

def generate_mock_data(num_records=1000):
    np.random.seed(42)
    random.seed(42)

    regions = ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Kolkata", "Hyderabad", "Pune", "Ahmedabad", "Jaipur", "Surat"]
    seasons = ["Summer", "Monsoon", "Post-Monsoon", "Winter"]

    data = []
    start_date = datetime(2022, 1, 1)

    for i in range(num_records):
        region = random.choice(regions)
        date = start_date + timedelta(days=random.randint(0, 730))
        month = date.month
        
        # Determine season based on month
        if month in [3, 4, 5]:
            season = "Summer"
        elif month in [6, 7, 8, 9]:
            season = "Monsoon"
        elif month in [10, 11]:
            season = "Post-Monsoon"
        else:
            season = "Winter"
            
        # Correlate features somewhat
        if region in ["Mumbai", "Delhi", "Kolkata"]:
            pop_density = np.random.randint(10000, 30000)
            urbanization = np.random.uniform(85, 99)
        elif region in ["Bengaluru", "Chennai", "Hyderabad"]:
            pop_density = np.random.randint(5000, 15000)
            urbanization = np.random.uniform(75, 90)
        else:
            pop_density = np.random.randint(2000, 8000)
            urbanization = np.random.uniform(50, 75)
            
        # Waste generated correlates with population density and urbanization
        base_waste = (pop_density * 0.05) + (urbanization * 10)
        # Add seasonal effect (more waste in summer and monsoon)
        if season == "Summer":
            base_waste *= 1.2
        elif season == "Monsoon":
            base_waste *= 1.3
            
        waste_generated = max(100, np.random.normal(base_waste, base_waste * 0.1))
        
        # Segregation and collection
        if region in ["Surat", "Pune", "Ahmedabad"]:
            seg_efficiency = np.random.uniform(60, 95)
            col_efficiency = np.random.uniform(80, 99)
        else:
            seg_efficiency = np.random.uniform(30, 75)
            col_efficiency = np.random.uniform(50, 90)

        data.append({
            "region": region,
            "date": date.strftime("%Y-%m-%d"),
            "season": season,
            "population_density": round(pop_density, 2),
            "urbanization_level": round(urbanization, 2),
            "waste_generated_tons": round(waste_generated, 2),
            "segregation_efficiency": round(seg_efficiency, 2),
            "collection_efficiency": round(col_efficiency, 2)
        })

    df = pd.DataFrame(data)
    
    # Save to CSV
    output_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(output_dir, exist_ok=True)
    csv_path = os.path.join(output_dir, 'solid_waste_data.csv')
    df.to_csv(csv_path, index=False)
    
    return df

if __name__ == "__main__":
    df = generate_mock_data(1000)
    print(f"Generated {len(df)} records.")

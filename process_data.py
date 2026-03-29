import pandas as pd

def transform_healthcare_data(facility_file, geo_file):
    # 1. Load the datasets
    df_hospitals = pd.read_csv(facility_file)
    df_geo = pd.read_csv(geo_file)

    # 2. Standardize Pincodes to prevent merge errors
    df_hospitals['Pincode'] = df_hospitals['Pincode'].astype(int)
    df_geo['Pincode'] = df_geo['Pincode'].astype(int)
    
    # Remove duplicate pincodes from the map file
    df_geo_unique = df_geo.drop_duplicates(subset='Pincode')

    # 3. Merge Datasets on Pincode
    master_df = pd.merge(df_hospitals, df_geo_unique, on='Pincode', how='inner')

    return master_df

if __name__ == "__main__":
    print("Starting Data Integration...")
    
    # Using your specific filenames
    try:
        master_data = transform_healthcare_data('hfr_synthetic.csv', 'pincode_map.csv')
        
        # --- THIS IS THE CRITICAL PART THAT CREATES THE FILE ---
        master_data.to_csv('master_healthcare_data.csv', index=False)
        # -------------------------------------------------------

        print("--- 1. Data Integration Success ---")
        print(f"Successfully mapped {len(master_data)} facilities to coordinates.")
        
        print("\n--- 2. Specialist 'Desert' Audit (First 5 Rows) ---")
        print(master_data[['Facility_Name', 'District_Name', 'Specialty']].head())
        
        print("\n[SUCCESS] master_healthcare_data.csv has been created in your folder.")
        
    except FileNotFoundError as e:
        print(f"Error: Could not find the input files. {e}")
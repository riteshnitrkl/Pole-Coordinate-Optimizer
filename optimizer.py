import pandas as pd
import numpy as np
from geopy.distance import geodesic
from sklearn.cluster import DBSCAN

MAX_DISTANCE = 30  # meters - radius for clustering nearby points

def remove_duplicate_poles(input_csv_path, output_csv_path, max_distance_m=MAX_DISTANCE):
    """
    Remove duplicate/near-duplicate pole coordinates using DBSCAN clustering.
    
    Strategy:
    1. Cluster points within max_distance_m using DBSCAN
    2. Keep the first (or centroid) point from each cluster
    3. Preserve original survey order
    4. Return cleaned dataframe + cleaning report
    """
    try:
        # Read CSV
        df = pd.read_csv(input_csv_path, encoding='utf-8')
        
        if 'Latitude' not in df.columns or 'Longitude' not in df.columns:
            print("❌ Error: CSV must have 'Latitude' and 'Longitude' columns")
            return False, None
        
        # Ensure numeric types
        df['Latitude'] = pd.to_numeric(df['Latitude'], errors='coerce')
        df['Longitude'] = pd.to_numeric(df['Longitude'], errors='coerce')
        df = df.dropna(subset=['Latitude', 'Longitude']).reset_index(drop=True)
        
        original_count = len(df)
        print(f"📊 Original points: {original_count}")
        
        # Convert lat/long to radians for DBSCAN (haversine metric)
        coords_rad = np.radians(df[['Latitude', 'Longitude']].values)
        
        # DBSCAN with haversine metric
        # eps = max_distance_m / 6371000 (Earth radius in meters)
        eps = max_distance_m / 6371000  
        
        clustering = DBSCAN(eps=eps, min_samples=1, metric='haversine').fit(coords_rad)
        df['cluster'] = clustering.labels_
        
        # For each cluster, keep the FIRST point (preserves survey order)
        cleaned_df = df.groupby('cluster').first().reset_index(drop=True)
        cleaned_df = cleaned_df[['Latitude', 'Longitude']]
        
        # Save cleaned data
        cleaned_df.to_csv(output_csv_path, index=False)
        
        # Generate report
        removed_count = original_count - len(cleaned_df)
        report = {
            'original_points': original_count,
            'cleaned_points': len(cleaned_df),
            'removed_duplicates': removed_count,
            'unique_clusters': len(df['cluster'].unique()),
            'max_distance_threshold_m': max_distance_m
        }
        
        print(f"Cleaned points: {len(cleaned_df)}")
        print(f"Removed duplicates: {removed_count}")
        print(f"Saved to: {output_csv_path}")
        
        return True, report
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False, None


def remove_duplicate_poles_by_distance(input_csv_path, output_csv_path, 
                                       max_distance_m=MAX_DISTANCE):
    """
    Alternative approach using simple distance-based deduplication.
    Slower but more explicit - removes points within max_distance_m of previous points.
    """
    try:
        df = pd.read_csv(input_csv_path, encoding='utf-8')
        
        if 'Latitude' not in df.columns or 'Longitude' not in df.columns:
            return False, None
        
        df['Latitude'] = pd.to_numeric(df['Latitude'], errors='coerce')
        df['Longitude'] = pd.to_numeric(df['Longitude'], errors='coerce')
        df = df.dropna(subset=['Latitude', 'Longitude']).reset_index(drop=True)
        
        original_count = len(df)
        cleaned_points = []
        removed_indices = []
        
        for idx, row in df.iterrows():
            current_point = (row['Latitude'], row['Longitude'])
            
            # Check distance to last kept point
            is_duplicate = False
            if cleaned_points:
                last_point = cleaned_points[-1]
                dist = geodesic(current_point, last_point).meters
                
                if dist < max_distance_m:
                    is_duplicate = True
                    removed_indices.append(idx)
            
            if not is_duplicate:
                cleaned_points.append(current_point)
        
        # Create output dataframe
        cleaned_df = pd.DataFrame(cleaned_points, columns=['Latitude', 'Longitude'])
        cleaned_df.to_csv(output_csv_path, index=False)
        
        removed_count = original_count - len(cleaned_points)
        report = {
            'original_points': original_count,
            'cleaned_points': len(cleaned_points),
            'removed_duplicates': removed_count,
            'removed_indices': removed_indices,
            'max_distance_threshold_m': max_distance_m
        }
        
        print(f"Cleaned points: {len(cleaned_points)}")
        print(f"Removed: {removed_count}")
        
        return True, report
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False, None

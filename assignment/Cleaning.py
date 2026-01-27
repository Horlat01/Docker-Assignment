import requests
import pandas as pd
import pyarrow.parquet as pq
from sqlalchemy import create_engine
from tqdm.auto import tqdm

# Database connection
ENGINE = create_engine('postgresql://root:root@localhost:5432/taxi_zone_lookup')

# Data type definitions
TRIP_DATA_DTYPE = {
    "VendorID": "Int64",
    "store_and_fwd_flag": "string",
    "RatecodeID": "Int64",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "ehail_fee": "Int64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "payment_type": "Int64",
    "trip_type": "Int64",
    "congestion_surcharge": "float64",
    "cbd_congestion_fee": "float64"
}

ZONE_DTYPE = {
    "LocationID": "Int64",
    "Borough": "string",
    "zone": "string",
    "service_zone": "string"
}


def download_file(url, output_file):
    """Download a file from URL and save locally."""
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    with open(output_file, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    print(f"Download completed: {output_file}")


def load_and_inspect_trip_data(file_path):
    """Load trip data, inspect, and apply dtype conversions."""
    df = pd.read_parquet(file_path)
    
    # Convert datetime columns
    df['lpep_pickup_datetime'] = pd.to_datetime(df['lpep_pickup_datetime'])
    df['lpep_dropoff_datetime'] = pd.to_datetime(df['lpep_dropoff_datetime'])
    
    # Apply dtype conversions
    df = df.astype(TRIP_DATA_DTYPE)
    
    print(df.info())
    return df


def parquet_iterator(path, batch_size, dtype):
    """Iterate through parquet file in batches."""
    parquet_file = pq.ParquetFile(path)
    
    for batch in parquet_file.iter_batches(batch_size=batch_size):
        df = batch.to_pandas()
        df['lpep_pickup_datetime'] = pd.to_datetime(df['lpep_pickup_datetime'])
        df['lpep_dropoff_datetime'] = pd.to_datetime(df['lpep_dropoff_datetime'])
        df = df.astype(dtype)
        yield df


def upload_trip_data(file_path, table_name='green_tripdata_2025_11', batch_size=200_000):
    """Upload trip data from parquet file to database in batches."""
    df_iter = parquet_iterator(file_path, batch_size, TRIP_DATA_DTYPE)
    
    for df_chunk in tqdm(df_iter, desc=f"Uploading {table_name}"):
        df_chunk.to_sql(
            name=table_name,
            con=ENGINE,
            if_exists='append',
            index=False
        )
    
    print(f"Upload completed: {table_name}")


def load_and_upload_zone_data(url):
    """Load taxi zone lookup data and upload to database."""
    df_iter = pd.read_csv(
        url,
        dtype=ZONE_dtype,
        iterator=True,
        chunksize=200_000
    )
    
    for df_chunk in tqdm(df_iter, desc="Uploading taxi_zone_lookup"):
        df_chunk.to_sql(
            name='taxi_zone_lookup',
            con=ENGINE,
            if_exists='append',
            index=False
        )
    
    print("Zone data upload completed")


if __name__ == "__main__":
    # Download trip data
    trip_url = "https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2025-11.parquet"
    trip_file = "green_tripdata_2025_11.parquet"
    download_file(trip_url, trip_file)
    
    # Upload trip data
    upload_trip_data(trip_file)
    
    # Download and upload zone data
    zone_url = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/misc/taxi_zone_lookup.csv"
    load_and_upload_zone_data(zone_url)
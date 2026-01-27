question 3

SELECT COUNT(*) as short_trips_count
 FROM green_tripdata_2025_11
 WHERE lpep_pickup_datetime >= '2025-11-01'
   AND lpep_pickup_datetime < '2025-12-01'
   AND trip_distance <= 1.0;



question 4

 WITH daily_max AS (
     SELECT 
         DATE(lpep_pickup_datetime) as pickup_date,
         MAX(trip_distance) as max_distance
     FROM "green_tripdata_2025-11"
     WHERE lpep_pickup_datetime >= '2025-11-01'
       AND lpep_pickup_datetime < '2025-12-01'
       AND trip_distance < 100
     GROUP BY DATE(lpep_pickup_datetime)
 )
 SELECT 
     pickup_date,
     max_distance
 FROM daily_max
 ORDER BY max_distance DESC
 LIMIT 1;


question 5
 SELECT 
     tz."Zone"
 FROM "green_tripdata_2025-11" gt
 JOIN taxi_zone_lookup tz ON gt."PULocationID" = tz."LocationID"
 WHERE DATE(gt.lpep_pickup_datetime) = '2025-11-18'
 GROUP BY tz."Zone"
 ORDER BY SUM(gt.total_amount) DESC
 LIMIT 1;



question 6
 WITH east_harlem_trips AS (
     SELECT 
         gt.*
     FROM "green_tripdata_2025-11" gt
     JOIN taxi_zone_lookup tz_pickup ON gt."PULocationID" = tz_pickup."LocationID"
     WHERE tz_pickup."Zone" = 'East Harlem North'
       AND gt.lpep_pickup_datetime >= '2025-11-01'
       AND gt.lpep_pickup_datetime < '2025-12-01'
 ),
 max_tip_trip AS (
     SELECT *
     FROM east_harlem_trips
     ORDER BY tip_amount DESC
     LIMIT 1
 )
 SELECT tz."Zone"
 FROM max_tip_trip mtt
 JOIN taxi_zone_lookup tz ON mtt."DOLocationID" = tz."LocationID";
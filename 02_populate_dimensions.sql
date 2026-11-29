USE spotify_history_demo;

-- Source: Table design.mysql-notebook.
-- Initial build: run Activities 1-3 after loading the first full export,
-- then run Activities 7-8. The first three inserts expect empty dimensions.
-- Later exports: after appending new events, run Activities 4-8.
-- Run only the activities for your stage when using the SQL editor.
-- The incremental date insert assumes the existing calendar is continuous
-- and the new export does not contain dates before its current start.

-- Date activities use MySQL's named time-zone tables. Check this first:
-- SELECT CONVERT_TZ('2024-07-01 12:00:00', 'UTC', 'Europe/Helsinki');
-- The expected result is 2024-07-01 15:00:00.
SET SESSION cte_max_recursion_depth = 7000;
SET SESSION lc_time_names = 'en_US';

-- Activity 1: Populate dim_track with the latest metadata per track URI.
INSERT INTO dim_track (
    spotify_track_uri, track_name, primary_artist_name, album_name
)
WITH tracks AS (
    SELECT
        spotify_track_uri,
        master_metadata_track_name,
        master_metadata_album_artist_name,
        master_metadata_album_album_name,
        ROW_NUMBER() OVER (
            PARTITION BY spotify_track_uri
            ORDER BY ts DESC, event_id DESC
        ) AS track_rank
    FROM streaming_history
    WHERE spotify_track_uri IS NOT NULL
)
SELECT
    spotify_track_uri,
    master_metadata_track_name,
    master_metadata_album_artist_name,
    master_metadata_album_album_name
FROM tracks
WHERE track_rank = 1;

-- Activity 2: Populate dim_episode with the latest metadata per episode URI.
INSERT INTO dim_episode (spotify_episode_uri, episode_name, show_name)
WITH episodes AS (
    SELECT
        spotify_episode_uri,
        episode_name,
        episode_show_name,
        ROW_NUMBER() OVER (
            PARTITION BY spotify_episode_uri
            ORDER BY ts DESC, event_id DESC
        ) AS episode_rank
    FROM streaming_history
    WHERE spotify_episode_uri IS NOT NULL
)
SELECT spotify_episode_uri, episode_name, episode_show_name
FROM episodes
WHERE episode_rank = 1;

-- Activity 3: Insert into dim_date. Converting UTC timestamps to Helsinki local time. (I choose Helsinki because most of the listening activities happened in Finland)
INSERT INTO dim_date (
date_key,
full_date,
year_number,
month_number,
month_name,
day_of_month)

WITH RECURSIVE date_generator AS (
SELECT 
DATE(
CONVERT_TZ(min(ts),
'UTC',
'Europe/Helsinki')
)  AS generated_date,
DATE(
CONVERT_TZ(max(ts),
'UTC',
'Europe/Helsinki')
) as latest_date
FROM streaming_history
UNION ALL
SELECT generated_date + INTERVAL 1 DAY,
latest_date
FROM date_generator
WHERE generated_date < latest_date)
SELECT 
CAST(
DATE_FORMAT(generated_date, '%Y%m%d') AS unsigned)
AS date_key,
generated_date,
YEAR(generated_date) ,
MONTH(generated_date),
MONTHNAME(generated_date),
DAY(generated_date)
FROM date_generator;

-- Activity 4: Add only track URIs missing after an incremental load. (I downloaded new updated data from spotify to include new tracks and episodes, so this will add only the new ones)
INSERT INTO dim_track (
    spotify_track_uri, track_name, primary_artist_name, album_name
)
WITH missing_tracks AS (
    SELECT
        t1.spotify_track_uri,
        t1.master_metadata_track_name,
        t1.master_metadata_album_artist_name,
        t1.master_metadata_album_album_name,
        ROW_NUMBER() OVER (
            PARTITION BY t1.spotify_track_uri
            ORDER BY t1.ts DESC, t1.event_id DESC
        ) AS track_rank
    FROM streaming_history AS t1
    LEFT JOIN dim_track AS t2
        ON t1.spotify_track_uri = t2.spotify_track_uri
    WHERE t1.spotify_track_uri IS NOT NULL
      AND t2.spotify_track_uri IS NULL
)
SELECT
    spotify_track_uri,
    master_metadata_track_name,
    master_metadata_album_artist_name,
    master_metadata_album_album_name
FROM missing_tracks
WHERE track_rank = 1;

-- Activity 5: Add only episode URIs missing after an incremental load.(I downloaded new updated data from spotify to include new tracks and episodes, so this will add only the new ones)
INSERT INTO dim_episode (spotify_episode_uri, episode_name, show_name)
WITH missing_episodes AS (
    SELECT
        t1.spotify_episode_uri,
        t1.episode_name,
        t1.episode_show_name,
        ROW_NUMBER() OVER (
            PARTITION BY t1.spotify_episode_uri
            ORDER BY t1.ts DESC, t1.event_id DESC
        ) AS episode_rank
    FROM streaming_history AS t1
    LEFT JOIN dim_episode AS t2
        ON t1.spotify_episode_uri = t2.spotify_episode_uri
    WHERE t1.spotify_episode_uri IS NOT NULL
      AND t2.spotify_episode_uri IS NULL
)
SELECT spotify_episode_uri, episode_name, episode_show_name
FROM missing_episodes
WHERE episode_rank = 1;

-- Activity 6: Extend the calendar only when the latest event reaches a new date. (Due to new updated data)
INSERT INTO dim_date (
    date_key, full_date, year_number, month_number, month_name, day_of_month
)
WITH RECURSIVE latest_date AS (
    SELECT DATE(CONVERT_TZ(MAX(ts), 'UTC', 'Europe/Helsinki')) AS max_date
    FROM streaming_history
),
date_generator AS (
    SELECT MAX(full_date) + INTERVAL 1 DAY AS generated_date
    FROM dim_date

    UNION ALL

    SELECT dg.generated_date + INTERVAL 1 DAY
    FROM date_generator AS dg
    CROSS JOIN latest_date AS ld
    WHERE dg.generated_date < ld.max_date
)
SELECT
    CAST(DATE_FORMAT(dg.generated_date, '%Y%m%d') AS UNSIGNED),
    dg.generated_date,
    YEAR(dg.generated_date),
    MONTH(dg.generated_date),
    MONTHNAME(dg.generated_date),
    DAY(dg.generated_date)
FROM date_generator AS dg
CROSS JOIN latest_date AS ld
WHERE dg.generated_date <= ld.max_date;

-- Activity 7: Link events to dim_date using the Helsinki date as a YYYYMMDD key.
UPDATE streaming_history
SET date_key = CAST(
    DATE_FORMAT(DATE(CONVERT_TZ(ts, 'UTC', 'Europe/Helsinki')), '%Y%m%d')
    AS UNSIGNED
)
WHERE date_key IS NULL
  AND event_id > 0;

-- Activity 8: Populate weekday labels and their Monday-to-Sunday sort order.
UPDATE dim_date
SET weekday_number = WEEKDAY(full_date) + 1,
    weekday_name = DAYNAME(full_date)
WHERE date_key > 0
  AND (weekday_number IS NULL OR weekday_name IS NULL);

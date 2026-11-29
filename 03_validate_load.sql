USE spotify_history_demo;

-- Compare these totals with the loader output.
SELECT COUNT(*) AS total_events, MIN(ts) AS first_utc, MAX(ts) AS last_utc
FROM streaming_history;

SELECT source_file, COUNT(*) AS events
FROM streaming_history
GROUP BY source_file
ORDER BY source_file;

-- After populating the dimensions, all three columns should return zero.
SELECT
    COUNT(CASE WHEN h.spotify_track_uri IS NOT NULL AND t.track_key IS NULL THEN 1 END) AS missing_track,
    COUNT(CASE WHEN h.spotify_episode_uri IS NOT NULL AND e.episode_key IS NULL THEN 1 END) AS missing_episode,
    COUNT(CASE WHEN d.date_key IS NULL THEN 1 END) AS missing_date
FROM streaming_history AS h
LEFT JOIN dim_track AS t ON t.spotify_track_uri = h.spotify_track_uri
LEFT JOIN dim_episode AS e ON e.spotify_episode_uri = h.spotify_episode_uri
LEFT JOIN dim_date AS d ON d.date_key = h.date_key;

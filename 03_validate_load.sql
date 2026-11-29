-- Activity 1: Compare the MySQL row count with the Python load result.
-- Project checkpoints: 77 pilot, 549240 full export, 556870 after the increment.
SELECT COUNT(*) AS total_events
FROM streaming_history;

-- Activity 2: Reconcile imports by original filename as well as by total.
-- The original full load covered 52 source files.
SELECT COUNT(DISTINCT source_file) AS distinct_source_files
FROM streaming_history;

SELECT source_file, COUNT(*) AS events
FROM streaming_history
GROUP BY source_file
ORDER BY source_file;

-- Activity 3: Check that event IDs are unique and required fields are present.
DESCRIBE streaming_history;

SELECT event_id, COUNT(*) AS records_with_id
FROM streaming_history
GROUP BY event_id
HAVING COUNT(*) > 1;

SELECT COUNT(*) AS records_missing_required_fields
FROM streaming_history
WHERE event_id IS NULL
   OR ts IS NULL
   OR ms_played IS NULL
   OR source_file IS NULL;

-- Activity 4: Check the playback duration range and look for negative values.
SELECT MIN(ms_played) AS shortest_play_ms,
       MAX(ms_played) AS longest_play_ms
FROM streaming_history;

SELECT COUNT(*) AS negative_durations
FROM streaming_history
WHERE ms_played < 0;

-- Activity 5: Review the playback flag combinations for values other than 0, 1, or NULL.
SELECT shuffle, skipped, offline, incognito_mode, COUNT(*) AS events
FROM streaming_history
GROUP BY shuffle, skipped, offline, incognito_mode;

-- Activity 6: Check timestamps against the expected UTC export window.
SELECT MIN(ts) AS first_utc, MAX(ts) AS last_utc
FROM streaming_history;

-- This window covers the loaded incremental export.
SELECT COUNT(*) AS records_outside_export_window
FROM streaming_history
WHERE ts < '2009-08-23'
   OR ts >= '2026-11-08';

-- Activity 7: Classify events and check for ambiguous or missing identifiers.
SELECT
    CASE
        WHEN spotify_track_uri IS NOT NULL THEN 'Track'
        WHEN audiobook_uri IS NOT NULL THEN 'Audiobook'
        WHEN spotify_episode_uri IS NOT NULL THEN 'Podcast/video'
        ELSE 'Unknown'
    END AS classification,
    COUNT(*) AS events
FROM streaming_history
GROUP BY classification;

SELECT COUNT(*) AS records_with_both_track_and_episode_uris
FROM streaming_history
WHERE spotify_track_uri IS NOT NULL
  AND spotify_episode_uri IS NOT NULL;

SELECT COUNT(*) AS records_with_audiobook_uris
FROM streaming_history
WHERE audiobook_uri IS NOT NULL;

-- Review unknown events in groups
-- to investigate these records after finding missing media identifiers.
SELECT offline_timestamp, COUNT(*) AS unknown_events,
       MIN(ms_played) AS shortest_play_ms, MAX(ms_played) AS longest_play_ms
FROM streaming_history
WHERE spotify_track_uri IS NULL
  AND spotify_episode_uri IS NULL
  AND audiobook_uri IS NULL
GROUP BY offline_timestamp
ORDER BY offline_timestamp;

-- Activity 8: After populating dimensions, check for missing matches.
-- Each count should return zero once the dimensions have been loaded.
SELECT
    COUNT(CASE WHEN h.spotify_track_uri IS NOT NULL AND t.track_key IS NULL THEN 1 END) AS missing_track,
    COUNT(CASE WHEN h.spotify_episode_uri IS NOT NULL AND e.episode_key IS NULL THEN 1 END) AS missing_episode,
    COUNT(CASE WHEN d.date_key IS NULL THEN 1 END) AS missing_date
FROM streaming_history AS h
LEFT JOIN dim_track AS t ON t.spotify_track_uri = h.spotify_track_uri
LEFT JOIN dim_episode AS e ON e.spotify_episode_uri = h.spotify_episode_uri
LEFT JOIN dim_date AS d ON d.date_key = h.date_key;

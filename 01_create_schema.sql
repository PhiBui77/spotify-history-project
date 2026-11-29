 

-- Activity 1: query for creating the streaming history table.
CREATE TABLE streaming_history (
    event_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    ts DATETIME NOT NULL COMMENT 'UTC playback timestamp',
    platform VARCHAR(255),
    ms_played INT UNSIGNED NOT NULL,
    conn_country CHAR(2),
    master_metadata_track_name VARCHAR(500),
    master_metadata_album_artist_name VARCHAR(500),
    master_metadata_album_album_name VARCHAR(500),
    spotify_track_uri VARCHAR(255),
    episode_name VARCHAR(500),
    episode_show_name VARCHAR(500),
    spotify_episode_uri VARCHAR(255),
    audiobook_title VARCHAR(500),
    audiobook_uri VARCHAR(255),
    audiobook_chapter_uri VARCHAR(255),
    audiobook_chapter_title VARCHAR(500),
    reason_start VARCHAR(50),
    reason_end VARCHAR(50),
    shuffle BOOLEAN NOT NULL,
    skipped BOOLEAN NOT NULL,
    offline BOOLEAN,
    offline_timestamp BIGINT UNSIGNED,
    incognito_mode BOOLEAN,
    source_file VARCHAR(255) NOT NULL,
    date_key INT
);

-- Activity 2: Store one row per Spotify track URI.
CREATE TABLE IF NOT EXISTS dim_track (
    track_key INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    spotify_track_uri VARCHAR(255) UNIQUE NOT NULL,
    track_name VARCHAR(500) NOT NULL,
    track_duration_ms INT UNSIGNED,
    release_year YEAR,
    primary_artist_id VARCHAR(50),
    primary_artist_name VARCHAR(500) NOT NULL,
    album_name VARCHAR(500) NOT NULL,
    selected_genre VARCHAR(255),
    genre_lookup_status VARCHAR(50) NOT NULL DEFAULT 'pending',
    genre_retrieved_at DATETIME
);

-- Activity 3: Store one row per Spotify episode URI.
CREATE TABLE dim_episode (
    episode_key INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    spotify_episode_uri VARCHAR(255) UNIQUE NOT NULL,
    episode_name VARCHAR(500) NOT NULL,
    spotify_show_id VARCHAR(50),
    show_name VARCHAR(500) NOT NULL,
    episode_duration_ms INT UNSIGNED,
    release_year YEAR,
    selected_show_category VARCHAR(255),
    category_lookup_status VARCHAR(50) NOT NULL DEFAULT 'pending',
    category_source VARCHAR(100),
    category_retrieved_at DATETIME,
    metadata_lookup_status VARCHAR(50) NOT NULL DEFAULT 'pending',
    metadata_retrieved_at DATETIME
);

-- Activity 3: Insert into dim_date.
CREATE TABLE dim_date (
    date_key INT PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    year_number SMALLINT NOT NULL,
    month_number TINYINT UNSIGNED NOT NULL,
    month_name VARCHAR(10) NOT NULL,
    day_of_month TINYINT UNSIGNED NOT NULL,
    weekday_number TINYINT UNSIGNED,
    weekday_name VARCHAR(10)
);


-- I added columns for genre, podcast category, and metadata lookup status
-- so I could enrich the data using the Spotify API.
-- I hit the API rate limit while testing episode metadata lookups and
-- paused the enrichment. Some episode metadata was populated during testing.
-- The columns remain in the schema, but the Power BI report does not rely on them.
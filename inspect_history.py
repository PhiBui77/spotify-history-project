from itertools import count
import json
from pathlib import Path

# Activity 1: Open the 2009 JSON export and count the listening events.
file_path = Path("Data") / "Raw" / "Streaming_History_Audio_2009.json"

with file_path.open(encoding="utf-8") as file:
    listening_history = json.load(file)

print(len(listening_history))



# Activity 2: Preview the record structure without printing its IP address.
print({field: value for field, value in listening_history[0].items() if field != "ip_addr"})

print(listening_history[0].keys())


# Activity 3: Check for missing track names and identify podcasts and audiobooks.
missing_track_names = 0

for record in listening_history:
    if record["master_metadata_track_name"] is None:
        missing_track_names += 1

print(missing_track_names)

podcast_records = 0
audiobook_records = 0

for record in listening_history:
    if record["episode_name"] is not None:
        podcast_records += 1

    if record["audiobook_title"] is not None:
        audiobook_records += 1

print("Podcast records:", podcast_records)
print("Audiobook records:", audiobook_records)


# Activity 4: Check the range of playback durations and flag zero or negative values.
play_times = []

for record in listening_history:
    play_times.append(record["ms_played"])

print("Shortest play in milliseconds:", min(play_times))
print("Longest play in milliseconds:", max(play_times))

zero_length_records = 0
negative_length_records = 0

for duration in play_times:
    if duration == 0:
        zero_length_records += 1

    if duration < 0:
        negative_length_records += 1

print("Zero-length records:", zero_length_records)
print("Negative-length records:", negative_length_records)

# Activity 5: Count skipped events and summarize their end reasons.
skipped_records = 0

for record in listening_history:
    if record["skipped"] is True:
        skipped_records += 1

print("Records marked as skipped:", skipped_records)

skipped_reason_counts = {}

for record in listening_history:
    if record["skipped"] is True:
        reason = record["reason_end"]

        if reason in skipped_reason_counts:
            skipped_reason_counts[reason] += 1
        else:
            skipped_reason_counts[reason] = 1

print("Reasons that skipped records ended:")

for reason, count in skipped_reason_counts.items():
    print(reason, count)

# Activity 6: Check whether offline flags and timestamps agree.
offline_records = 0
offline_without_timestamp = 0
online_with_offline_timestamp = 0

for record in listening_history:
    if record["offline"] is True:
        offline_records += 1

        if record["offline_timestamp"] is None:
            offline_without_timestamp += 1

    if record["offline"] is False:
        if record["offline_timestamp"] is not None:
            online_with_offline_timestamp += 1

print("Offline records:", offline_records)
print("Offline records without timestamp:", offline_without_timestamp)
print("Online records with offline timestamp:", online_with_offline_timestamp)

# Activity 7: Parse the timestamps and check that they fall within 2009.
from datetime import datetime

valid_timestamps = []
invalid_timestamp_count = 0
timestamps_outside_2009 = 0

for record in listening_history:
    timestamp_text = record["ts"]

    try:
        timestamp = datetime.fromisoformat(timestamp_text.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError):
        invalid_timestamp_count += 1
        continue

    valid_timestamps.append(timestamp)

    if timestamp.year != 2009:
        timestamps_outside_2009 += 1

print("Invalid timestamps:", invalid_timestamp_count)
print("Timestamps outside 2009:", timestamps_outside_2009)

if valid_timestamps:
    print("Earliest timestamp:", min(valid_timestamps))
    print("Latest timestamp:", max(valid_timestamps))

    # Activity 8: Compare complete records to find exact duplicates.
    unique_records = []
    duplicate_count = 0
    for record in listening_history:
        if record in unique_records:
            duplicate_count += 1
        else:
            unique_records.append(record)

print("Exact duplicate records:", duplicate_count)

# Activity 9: Preview a prepared record with the IP removed and its source added.
private_fields = {"ip_addr"}
first_record = listening_history[0]
prepared_record = {}

for field_name, field_value in first_record.items():
    if field_name not in private_fields:
        prepared_record[field_name] = field_value

prepared_record["source_file"] = file_path.name

print("Prepared record:")
print(prepared_record)

# Activity 10: Prepare every pilot record and check the count, privacy field, and source.
prepared_history = []

for record in listening_history:
    prepared_record = {}

    for field_name, field_value in record.items():
        if field_name not in private_fields:
            prepared_record[field_name] = field_value

    prepared_record["source_file"] = file_path.name
    prepared_history.append(prepared_record)

print("Original record count:", len(listening_history))
print("Prepared record count:", len(prepared_history))

ip_addresses_found = 0

for record in prepared_history:
    if "ip_addr" in record:
        ip_addresses_found += 1

print("IP address fields in prepared data:", ip_addresses_found)

incorrect_source_files = 0

for record in prepared_history:
    if record.get("source_file") != file_path.name:
        incorrect_source_files += 1

print("Records with a missing or incorrect source file:", incorrect_source_files)

# Activity 11: Save the prepared pilot in a separate file.
prepared_folder = Path("Data") / "Prepared"
prepared_folder.mkdir(parents=True, exist_ok=True)

prepared_file = prepared_folder / "prepared_streaming_history_2009.json"

with prepared_file.open("w", encoding="utf-8") as file:
    json.dump(prepared_history, file, ensure_ascii=False, indent=2)

print("Prepared data saved to:", prepared_file)


# Activity 12: Reopen the saved copy and repeat the validation checks.
with prepared_file.open(encoding="utf-8") as file:
    saved_prepared_history = json.load(file)

saved_ip_fields = 0
saved_source_errors = 0

for record in saved_prepared_history:
    if "ip_addr" in record:
        saved_ip_fields += 1

    if record.get("source_file") != file_path.name:
        saved_source_errors += 1

print("Saved record count:", len(saved_prepared_history))
print(
    "Saved count matches original:",
    len(saved_prepared_history) == len(listening_history)
)
print("IP address fields in saved data:", saved_ip_fields)
print("Source-file errors in saved data:", saved_source_errors)

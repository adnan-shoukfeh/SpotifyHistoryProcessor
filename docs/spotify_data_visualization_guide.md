# Visualizing Your Spotify Streaming History

A practical guide for exploring your listening patterns through data visualization, with a focus on Houdini workflows.

---

## Understanding the Data Fields

Your Spotify Extended Streaming History contains detailed metadata about every track you've played. Here's what each field means:

### Time & Location
- **`ts`** (timestamp): When the track *stopped* playing, in UTC format (`2025-09-29T19:17:33Z`)
- **`conn_country`**: Two-letter country code where you listened (e.g., `"US"`)
- **`ip_addr`**: Your IP address during playback (privacy note: you may want to remove this before sharing)

### Playback Details
- **`ms_played`**: Milliseconds you listened (e.g., `229976` = ~3.8 minutes)
- **`platform`**: Device/app used (`"iOS 15.0.1 (iPhone10,6)"`, `"cast"`, `"Android"`, etc.)
- **`offline`**: Whether you were listening offline (`true`/`false`)
- **`offline_timestamp`**: Unix timestamp of when offline listening occurred

### Track Information
- **`master_metadata_track_name`**: Song title
- **`master_metadata_album_artist_name`**: Artist or band name
- **`master_metadata_album_album_name`**: Album name
- **`spotify_track_uri`**: Unique Spotify identifier (`spotify:track:6ZaiqbV2GfUtrUlhsu58fN`)

### Podcast/Audiobook Data
- **`episode_name`** / **`episode_show_name`**: Podcast episode and show names (null for music)
- **`spotify_episode_uri`**: Unique podcast identifier
- **`audiobook_title`** / **`audiobook_uri`**: Audiobook information (null for music/podcasts)

### Listening Behavior
- **`reason_start`**: How the track began (`"trackdone"`, `"fwdbtn"`, `"backbtn"`, `"playbtn"`, etc.)
- **`reason_end`**: How it ended (`"trackdone"`, `"fwdbtn"`, `"endplay"`, etc.)
- **`shuffle`**: Was shuffle mode on?
- **`skipped`**: Did you skip before completion?
- **`incognito_mode`**: Private session? (won't affect recommendations)

---

## Interesting Patterns to Visualize

### Temporal Patterns
- **Listening habits over time**: How do your music tastes evolve? Track genre shifts, discover your "musical eras"
- **Daily/weekly rhythms**: When do you listen most? Visualize hourly patterns, compare weekdays vs. weekends
- **Seasonal trends**: Does your music mood change with the seasons?
- **Listen duration patterns**: Are you a full-song listener or a skipper? Track completion rates

### Artist & Genre Analysis
- **Top artists over time**: Watch your favorite artists rise and fall in your rotation
- **Artist loyalty**: Who do you return to consistently vs. one-hit wonders?
- **Discovery patterns**: How quickly do new artists enter your heavy rotation?
- **Genre clustering**: Map similar artists/albums in musical space

### Listening Behavior
- **Skip patterns**: Which songs/artists do you skip most?
- **Platform preferences**: Do you listen differently on phone vs. desktop vs. smart speaker?
- **Shuffle vs. intentional**: How often do you let algorithms choose vs. manual selection?
- **Repeat behavior**: Track your most-replayed songs and obsession cycles

### Geospatial Data
- **Where you listen**: Map listening locations (requires `conn_country` analysis)
- **Travel patterns**: Correlate location changes with music choices

---

## Visualizing in Houdini

Houdini excels at procedural, data-driven 3D visualization. Here's how to approach Spotify data:

### Why Houdini?

**Strengths:**
- Procedural workflows perfect for time-series data
- Powerful point cloud and particle systems for representing thousands of listening events
- Excellent at creating abstract, artistic visualizations
- VEX (Houdini's expression language) is ideal for data manipulation
- Can export to multiple formats (renders, real-time, interactive)

**Considerations:**
- Steeper learning curve than pure data viz tools (Python libraries, Tableau)
- Overkill for simple charts—best for creative/artistic interpretations
- Requires comfort with 3D space and procedural thinking

### Visualization Ideas for Houdini

**1. Temporal Spirals & Ribbons**
Create a spiral where each revolution = 1 day/week/month. Color by artist, height by listen time. Great for seeing rhythms and patterns.

**2. Point Cloud Constellations**
Each listen = a point in 3D space. Position by time (X), artist (Y), and duration (Z). Cluster similar artists, connect repeated listens.

**3. Audio-Reactive Geometry**
Use actual audio files with CHOPs (Channel Operators) to drive geometry based on the songs you listened to most.

**4. Particle Flow Systems**
Emit particles when songs play. Color/size by artist. Trail length = song duration. Watch your listening history flow like a river.

**5. Generative Album Art Landscapes**
Generate terrain heightmaps from listening intensity. Each artist = a mountain range, height = play count.

**6. Time-Based Instancing**
Instance album artwork or artist logos at temporal positions. Create a 3D timeline you can fly through.

---

## Technical Workflow

### Data Pipeline

**Step 1: Prepare Your Data**
```bash
python merge_spotify_history.py <input_dir> <output_dir>
# Output: spotify_streaming_history_combined.csv
# AND
# Output: spotify_streaming_history_combined.json
```

**Step 2: Enrich the Data (Optional)**
Add derived fields that make visualization easier:

- Convert `ms_played` to minutes/hours
- Extract hour/day/month from `ts` timestamp
- Calculate completion percentage (requires track duration lookup via Spotify API)
- Add genre tags (via Spotify API or Last.fm)
- Group artists into broader categories

**Step 3: Import to Houdini**

**Method A: CSV Import (Simplest)**
Use File SOP → set to read CSV → Houdini creates points automatically

**Method B: Python Script (Most Flexible)**
Write a Python SOP that reads the JSON/CSV and creates points with attributes:
```python
# Pseudocode for Python SOP
import json
import hou

with open('spotify_history.json', 'r') as f:
    data = json.load(f)

geo = hou.pwd().geometry()
for record in data:
    pt = geo.createPoint()
    pt.setAttribValue('track_name', record['master_metadata_track_name'])
    pt.setAttribValue('ms_played', record['ms_played'])
    pt.setAttribValue('timestamp', record['ts'])
    # ... set more attributes
```

**Step 4: Manipulate with VEX**
Use VEX in Attribute Wrangle nodes to:
- Convert timestamps to positions
- Map categorical data (artists) to colors
- Calculate derived values
- Filter and group points

**Step 5: Visualize**
Use Houdini's toolset:
- **Copy to Points**: Instance geometry per listen
- **Trail SOP**: Create motion trails for temporal flow
- **Scatter/Relax**: Distribute points artistically
- **Vellum/Pyro**: Physics simulations driven by data
- **Color Ramps**: Map data values to visual gradients

**Step 6: Render or Export**
- Mantra/Karma/Redshift for high-quality renders
- Export to game engines (Unity/Unreal) for interactive experiences
- Create animated sequences

---

## Recommended Tech Stack

### Essential Tools

**Python** (Data Processing)
- `pandas`: Clean, filter, aggregate your data
- `datetime`: Parse and manipulate timestamps
- `requests`: Fetch additional data from Spotify API

**Houdini** (Visualization)
- VEX for attribute manipulation
- Python SOPs for data import
- CHOPs for audio integration (if using actual tracks)

### Optional but Useful

**For Pre-Processing:**
- `matplotlib`/`seaborn`: Quick exploratory plots before diving into 3D
- `plotly`: Interactive 2D charts to identify interesting patterns first

**For Enrichment:**
- Spotify Web API: Add genre, audio features (danceability, energy, tempo)
- Last.fm API: Genre tagging and similar artist data

**For Advanced Houdini Work:**
- TOPs (Task Operator Network): Batch processing for large datasets
- COPs (Compositing): Post-process renders
- CHOPs: Integrate actual audio for reactive visualizations

---

## Getting Started: A Simple Project

**Goal:** Create a 3D timeline of your most-played artists

1. **Export your top 50 artists** using Python/pandas groupby
2. **Import CSV to Houdini** as points (File SOP)
3. **Use time as X-axis**, play count as Y-axis (Attribute Wrangle)
4. **Color by artist** (use a color ramp mapped to artist ID)
5. **Instance simple geometry** at each point (Copy to Points)
6. **Add trails** to show continuity over time (Trail SOP)
7. **Render** a turntable animation

**Time estimate:** 2-4 hours for first attempt

---

## Key Insights to Remember

- **Start simple**: Make basic 2D plots in Python first to understand your data
- **Houdini is for art**: Use it when you want something beautiful/experimental, not just informative
- **Iterate**: Your first Houdini setup will be messy—refine it
- **Think procedurally**: Design setups that update automatically when data changes
- **Combine tools**: Python for processing, Houdini for visualization, external tools for color grading

**Most importantly:** There's no "right" way to visualize this data. The best approach is whatever reveals patterns that are meaningful *to you*.

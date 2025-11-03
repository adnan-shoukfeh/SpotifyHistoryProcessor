"""
Spotify API Integration

Handles enrichment from Spotify Web API.
"""

from typing import Any, Dict, Optional

# import requests  # Uncomment when implementing API calls


class SpotifyAPIEnricher:
    """
    Handles enrichment from Spotify API.
    Requires Spotify API credentials (Client ID & Secret).
    
    Get credentials from: https://developer.spotify.com/dashboard
    """

    def __init__(
        self, client_id: Optional[str] = None, client_secret: Optional[str] = None
    ):
        """
        Initialize with Spotify API credentials.

        Args:
            client_id: Spotify API client ID
            client_secret: Spotify API client secret
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        self.track_cache = {}  # Cache to avoid repeated API calls

    def authenticate(self) -> bool:
        """
        Get Spotify API access token using client credentials flow.
        
        Returns:
            True if authentication successful, False otherwise
        """
        if not self.client_id or not self.client_secret:
            print("⚠️  Warning: No Spotify API credentials provided")
            return False

        # TODO: Implement OAuth authentication
        # import requests
        # auth_url = 'https://accounts.spotify.com/api/token'
        # auth_response = requests.post(auth_url, {
        #     'grant_type': 'client_credentials',
        #     'client_id': self.client_id,
        #     'client_secret': self.client_secret,
        # })
        # if auth_response.status_code == 200:
        #     self.access_token = auth_response.json()['access_token']
        #     return True
        # return False

        print("⚠️  Warning: Spotify API authentication not yet implemented")
        return False

    def get_track_info(self, track_uri: str) -> Dict[str, Any]:
        """
        Fetch track information from Spotify API.
        
        Returns track details including:
        - track_duration_ms: Track length in milliseconds
        - track_popularity: Popularity score (0-100)
        - genres: Comma-separated list of genres
        - danceability, energy, valence, tempo: Audio features

        Args:
            track_uri: Spotify track URI (e.g., "spotify:track:...")

        Returns:
            Dictionary with track information
        """
        if not self.access_token:
            return {}

        # Check cache first
        if track_uri in self.track_cache:
            return self.track_cache[track_uri]

        # TODO: Implement API call
        # import requests
        # track_id = track_uri.split(':')[-1]
        # headers = {'Authorization': f'Bearer {self.access_token}'}
        #
        # # Get track details
        # track_url = f'https://api.spotify.com/v1/tracks/{track_id}'
        # track_response = requests.get(track_url, headers=headers)
        #
        # if track_response.status_code != 200:
        #     return {}
        #
        # track_data = track_response.json()
        #
        # # Get audio features
        # features_url = f'https://api.spotify.com/v1/audio-features/{track_id}'
        # features_response = requests.get(features_url, headers=headers)
        # features_data = features_response.json() if features_response.status_code == 200 else {}
        #
        # # Extract artist genres
        # genres = []
        # if track_data.get('artists'):
        #     artist_id = track_data['artists'][0]['id']
        #     artist_url = f'https://api.spotify.com/v1/artists/{artist_id}'
        #     artist_response = requests.get(artist_url, headers=headers)
        #     if artist_response.status_code == 200:
        #         genres = artist_response.json().get('genres', [])
        #
        # result = {
        #     'track_duration_ms': track_data.get('duration_ms'),
        #     'track_popularity': track_data.get('popularity'),
        #     'genres': ','.join(genres) if genres else None,
        #     'danceability': features_data.get('danceability'),
        #     'energy': features_data.get('energy'),
        #     'valence': features_data.get('valence'),
        #     'tempo': features_data.get('tempo'),
        #     'acousticness': features_data.get('acousticness'),
        #     'instrumentalness': features_data.get('instrumentalness'),
        #     'speechiness': features_data.get('speechiness'),
        #     'key': features_data.get('key'),
        #     'mode': features_data.get('mode'),
        #     'time_signature': features_data.get('time_signature'),
        # }
        #
        # # Cache the result
        # self.track_cache[track_uri] = result
        # return result

        return {}

    def enrich_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add Spotify API data to a record.

        Args:
            record: Record dictionary containing spotify_track_uri or track_uri

        Returns:
            Dictionary with enriched fields
        """
        track_uri = record.get("spotify_track_uri") or record.get("track_uri")

        if not track_uri:
            return {}

        return self.get_track_info(track_uri)

    def clear_cache(self) -> None:
        """Clear the track information cache."""
        self.track_cache.clear()
        print("✅ Cache cleared")

    def get_cache_size(self) -> int:
        """
        Get the number of cached tracks.
        
        Returns:
            Number of tracks in cache
        """
        return len(self.track_cache)

    def save_cache(self, filepath: str) -> None:
        """
        Save cache to a JSON file for reuse.
        
        Args:
            filepath: Path to save cache file
        """
        import json
        from pathlib import Path

        cache_file = Path(filepath)
        cache_file.parent.mkdir(parents=True, exist_ok=True)

        with open(cache_file, "w", encoding="utf-8") as f:
            json.dump(self.track_cache, f, indent=2)

        print(f"✅ Cache saved to {cache_file} ({len(self.track_cache)} tracks)")

    def load_cache(self, filepath: str) -> None:
        """
        Load cache from a JSON file.
        
        Args:
            filepath: Path to cache file
        """
        import json
        from pathlib import Path

        cache_file = Path(filepath)

        if not cache_file.exists():
            print(f"⚠️  Cache file not found: {cache_file}")
            return

        with open(cache_file, "r", encoding="utf-8") as f:
            self.track_cache = json.load(f)

        print(f"✅ Cache loaded from {cache_file} ({len(self.track_cache)} tracks)")


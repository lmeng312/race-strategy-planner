"""
Reddit API Client
Handles Reddit API interactions for gathering race insights from runners with similar goal times
"""

import os
import re
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import praw
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "race-strategy-planner/1.0")
REDDIT_USERNAME = os.getenv("REDDIT_USERNAME")
REDDIT_PASSWORD = os.getenv("REDDIT_PASSWORD")


class RedditClient:
    """Client for interacting with Reddit API to gather race insights"""
    
    def __init__(self):
        """Initialize Reddit client with credentials"""
        self.reddit = None
        if REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET:
            try:
                self.reddit = praw.Reddit(
                    client_id=REDDIT_CLIENT_ID,
                    client_secret=REDDIT_CLIENT_SECRET,
                    user_agent=REDDIT_USER_AGENT,
                    username=REDDIT_USERNAME if REDDIT_USERNAME else None,
                    password=REDDIT_PASSWORD if REDDIT_PASSWORD else None
                )
                # Test connection
                self.reddit.user.me() if REDDIT_USERNAME else None
            except Exception as e:
                print(f"⚠️  Reddit API initialization failed: {e}")
                self.reddit = None
    
    def is_configured(self) -> bool:
        """Check if Reddit API is properly configured"""
        return self.reddit is not None and REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET
    
    def _normalize_race_name(self, race_name: str) -> str:
        """Convert race name to potential subreddit format"""
        # Remove common words and normalize
        name = race_name.lower()
        name = name.replace("marathon", "").replace("half marathon", "").replace("half", "")
        name = name.replace("race", "").replace("run", "")
        name = name.strip().replace(" ", "")
        return name
    
    def _get_race_specific_subreddits(self, race_name: str, location: Optional[str] = None) -> List[str]:
        """Generate potential race-specific subreddit names"""
        subreddits = []
        
        # Try race name variations
        normalized = self._normalize_race_name(race_name)
        if normalized:
            subreddits.append(normalized)
            subreddits.append(f"{normalized}marathon")
        
        # Try with location
        if location:
            location_clean = location.lower().replace(",", "").replace(" ", "")
            if location_clean:
                subreddits.append(f"{location_clean}marathon")
                subreddits.append(f"{normalized}{location_clean}" if normalized else None)
        
        # Common race-specific subreddits
        race_lower = race_name.lower()
        if "boston" in race_lower:
            subreddits.append("bostonmarathon")
        elif "chicago" in race_lower:
            subreddits.append("chicagomarathon")
        elif "new york" in race_lower or "nyc" in race_lower:
            subreddits.append("nycmarathon")
        elif "london" in race_lower:
            subreddits.append("londonmarathon")
        elif "berlin" in race_lower:
            subreddits.append("berlinmarathon")
        
        # Filter out None values and return unique
        return list(set([s for s in subreddits if s]))
    
    def _extract_time_from_text(self, text: str) -> Optional[int]:
        """Extract goal time in seconds from text (e.g., '3:30:00', '3h30m', '210 minutes')"""
        if not text:
            return None
        
        text_lower = text.lower()
        
        # Pattern: HH:MM:SS or MM:SS
        time_pattern = r'(\d{1,2}):(\d{2}):(\d{2})'
        match = re.search(time_pattern, text)
        if match:
            hours, minutes, seconds = map(int, match.groups())
            return hours * 3600 + minutes * 60 + seconds
        
        # Pattern: XhYmZs or Xh Ymin Zsec
        pattern = r'(\d+)\s*h(?:ours?)?\s*(\d+)?\s*m(?:in(?:utes?)?)?\s*(\d+)?\s*s(?:ec(?:onds?)?)?'
        match = re.search(pattern, text_lower)
        if match:
            hours = int(match.group(1))
            minutes = int(match.group(2)) if match.group(2) else 0
            seconds = int(match.group(3)) if match.group(3) else 0
            return hours * 3600 + minutes * 60 + seconds
        
        # Pattern: X minutes or X mins
        pattern = r'(\d+)\s*(?:min(?:utes?)?|mins)'
        match = re.search(pattern, text_lower)
        if match:
            minutes = int(match.group(1))
            return minutes * 60
        
        return None
    
    def search_subreddits(self, subreddit_list: List[str], query: str, limit_per_subreddit: int = 25) -> List[Dict[str, Any]]:
        """Search multiple subreddits for posts matching query"""
        if not self.is_configured():
            return []
        
        results = []
        for subreddit_name in subreddit_list:
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                # Search for posts
                for post in subreddit.search(query, limit=limit_per_subreddit, sort='relevance', time_filter='all'):
                    # Get top comments
                    post.comments.replace_more(limit=0)
                    top_comments = [c.body for c in post.comments.list()[:10] if hasattr(c, 'body')]
                    
                    results.append({
                        "title": post.title,
                        "selftext": post.selftext,
                        "score": post.score,
                        "created_utc": post.created_utc,
                        "url": post.url,
                        "subreddit": subreddit_name,
                        "comments": top_comments,
                        "author": str(post.author) if post.author else None
                    })
            except Exception as e:
                # Subreddit might not exist or be private
                print(f"⚠️  Error searching r/{subreddit_name}: {e}")
                continue
        
        return results
    
    def filter_by_goal_time(self, posts: List[Dict[str, Any]], goal_time_seconds: int, tolerance_minutes: int = 5) -> List[Dict[str, Any]]:
        """Filter posts/comments by goal time similarity (±tolerance)"""
        if not goal_time_seconds:
            return posts
        
        tolerance_seconds = tolerance_minutes * 60
        filtered = []
        
        for post in posts:
            # Check post title and text
            text_to_check = f"{post.get('title', '')} {post.get('selftext', '')}"
            post_time = self._extract_time_from_text(text_to_check)
            
            # Check comments
            comment_times = []
            for comment in post.get('comments', []):
                comment_time = self._extract_time_from_text(comment)
                if comment_time:
                    comment_times.append(comment_time)
            
            # Include if post time matches or any comment time matches
            if post_time and abs(post_time - goal_time_seconds) <= tolerance_seconds:
                filtered.append(post)
            elif comment_times and any(abs(ct - goal_time_seconds) <= tolerance_seconds for ct in comment_times):
                filtered.append(post)
        
        return filtered
    
    def search_race_discussions(self, race_name: str, location: Optional[str], goal_time_seconds: Optional[int], tolerance_minutes: int = 5) -> List[Dict[str, Any]]:
        """Search for race discussions with similar goal times"""
        if not self.is_configured():
            return []
        
        all_results = []
        
        # Priority 1: Race-specific subreddits
        race_specific_subs = self._get_race_specific_subreddits(race_name, location)
        queries = [
            f"{race_name}",
            f"{race_name} goal time",
            f"{race_name} strategy",
            f"{race_name} tips",
            f"{race_name} pacing"
        ]
        
        if location:
            queries.extend([
                f"{race_name} {location}",
                f"{race_name} {location} goal time"
            ])
        
        # Search race-specific subreddits first
        for subreddit in race_specific_subs:
            for query in queries:
                try:
                    results = self.search_subreddits([subreddit], query, limit_per_subreddit=10)
                    all_results.extend(results)
                except Exception as e:
                    print(f"⚠️  Error searching r/{subreddit}: {e}")
                    continue
        
        # Priority 2: General subreddits (fallback)
        general_subreddits = ["running", "marathon", "AdvancedRunning"]
        for subreddit in general_subreddits:
            for query in queries:
                try:
                    results = self.search_subreddits([subreddit], query, limit_per_subreddit=5)
                    all_results.extend(results)
                except Exception as e:
                    print(f"⚠️  Error searching r/{subreddit}: {e}")
                    continue
        
        # Remove duplicates (by URL)
        seen_urls = set()
        unique_results = []
        for result in all_results:
            if result.get('url') not in seen_urls:
                seen_urls.add(result['url'])
                unique_results.append(result)
        
        # Filter by goal time if provided
        if goal_time_seconds:
            unique_results = self.filter_by_goal_time(unique_results, goal_time_seconds, tolerance_minutes)
        
        return unique_results
    
    def extract_insights(self, posts_and_comments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract structured insights from Reddit posts and comments"""
        if not posts_and_comments:
            return {
                "summary": "No Reddit discussions found for this race.",
                "course_tips": [],
                "weather_patterns": [],
                "pacing_strategies": [],
                "common_mistakes": [],
                "source_count": 0,
                "subreddits_searched": []
            }
        
        # Combine all text
        all_text = []
        subreddits_searched = set()
        
        for post in posts_and_comments:
            subreddits_searched.add(post.get('subreddit', 'unknown'))
            if post.get('title'):
                all_text.append(f"Title: {post['title']}")
            if post.get('selftext'):
                all_text.append(f"Post: {post['selftext']}")
            for comment in post.get('comments', []):
                all_text.append(f"Comment: {comment}")
        
        combined_text = "\n".join(all_text[:5000])  # Limit to avoid token limits
        
        # Use LLM to extract structured insights
        # This will be called from the main file where LLM is available
        return {
            "raw_text": combined_text,
            "posts": posts_and_comments,
            "source_count": len(posts_and_comments),
            "subreddits_searched": list(subreddits_searched)
        }


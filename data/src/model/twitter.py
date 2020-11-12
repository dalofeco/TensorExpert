from typing import Optional
from typing import List

TweetAnnotationMapping = {}

TweetLocationMapping = {
    "place_id": str,
    "type": str,
    "coordinates": str,
}

TweetMapping = {
    "id": str,
    "user_id": str,
    "username": str,
    "user_name": str,
    "user_followers": int,
    "user_following": int,
    "user_tweets": int,
    "user_listed": int,
    "user_verified": bool,
    "text": str,
    "created_at": str,
    "annotations": list,  # List[TweetAnnotationMapping]],
    "mentions": list,  # OptionalList[str]],
    "cashtags": list,  # Optional[List[str]],
    "hashtags": list,  # Optional[List[str]],
    "urls": list,  # Optional[List[str]],
    "location": TweetLocationMapping,  # Optional[TweetLocationMapping],
    "lang": str,  # Optional[str],
    "source": str,  # Optional[str],
    "rules": list,  # List[str],
}
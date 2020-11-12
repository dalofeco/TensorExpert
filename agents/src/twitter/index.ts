/* eslint-disable @typescript-eslint/lines-between-class-members */
import { TEError } from '../error';

interface TweetAnnotation {
  probability: number;
  type: string;
  text: string;
}

interface TweetLocation {
  place_id?: string;
  type?: string;
  coordinates?: number[];
}

class TweetClass {
  id: string = '';
  user_id: string = '';
  username: string = '';
  user_name: string = '';
  user_followers: number = 0;
  user_following: number = 0;
  user_tweets: number = 0;
  user_listed: number = 0;
  user_verified: boolean = false;
  text: string = '';
  created_at: string = '';
  annotations?: TweetAnnotation[];
  mentions?: string[];
  cashtags?: string[];
  hashtags?: string[];
  urls?: string[];
  location?: TweetLocation;
  lang?: string;
  source?: string;
  rules: string[] = [];
}

export interface Tweet extends TweetClass {}
type TweetPropsType = Array<keyof Tweet>;
export const TweetProps: TweetPropsType = Object.keys(new TweetClass()) as TweetPropsType;

export interface RawTweetData {
  data?: RawTweet;
  matching_rules: {
    id: number;
    tag: string;
  }[];
  includes?: RawTweetExpansions;
}

// Tweet from Twitter API
export interface RawTweet {
  id: string;
  created_at: string; // iso date format
  source: string; // source of tweet thingy
  text: string;
  lang?: string;
  author_id: string;
  entities?: {
    annotations?: {
      start: number;
      end: number;
      probability: 0.626;
      type: string;
      normalized_text: string;
    }[];
    context_annotations?: {
      [type: string]: {
        id: string;
        name: string;
        description: string;
      };
    }[];
    cashtags?: {
      start: number;
      end: number;
      tag: string;
    }[];
    hashtags?: {
      start: number;
      end: number;
      tag: string;
    }[];
    mentions?: {
      start: number;
      end: number;
      username: string;
    }[];
    urls?: {
      start: number;
      end: number;
      url: string;
      expanded_url: string;
      display_url: string;
    }[];
  };
  geo?: {
    place_id?: string;
    coordinates?: {
      type: string;
      coordinates: number[];
    };
  };
}

export interface RawTweetExpansions {
  users?: {
    id: string;
    name: string;
    username: string;
    created_at: string;
    verified: boolean;
    public_metrics?: {
      followers_count: number;
      following_count: number;
      tweet_count: number;
      listed_count: number;
    };
  }[];
}

export class TwitterApiError extends TEError {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, TwitterApiError.prototype);
  }
}

export class TwitterRateLimitingError extends TwitterApiError {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, TwitterRateLimitingError.prototype);
  }
}

export class RawTweetParseError extends TwitterApiError {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, RawTweetParseError.prototype);
  }
}

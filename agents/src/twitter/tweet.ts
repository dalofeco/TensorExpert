import { Tweet, RawTweetData, RawTweetParseError } from '.';
import { WinstonModuleLog } from '../config/winston';

// Define module logger
const logger = WinstonModuleLog('twitter.tweet');

export const tweetMandatoryFields: (keyof Tweet)[] = [
  'id',
  'user_id',
  'username',
  'user_name',
  'user_followers',
  'user_following',
  'user_tweets',
  'text',
  'created_at',
];

export const tweetFields: { [key: string]: string } = {
  'tweet.fields': 'author_id,context_annotations,created_at,entities,geo,lang,source',
  'user.fields': 'id,created_at,username,name,verified,public_metrics',
  expansions: 'author_id',
};

export const parseRawTweet = (raw: any): Tweet | undefined => {
  try {
    const rawTweetData = raw as Partial<RawTweetData>;
    const rawTweet = rawTweetData.data;
    const rawTweetExpansions = rawTweetData.includes;
    const rawTweetRules = rawTweetData.matching_rules;
    if (!rawTweet || !rawTweetExpansions)
      throw new RawTweetParseError(`Insufficient tweet data: ${JSON.stringify(rawTweetData, null, 2)}`);

    // Get and mandate author
    const author = rawTweetExpansions.users?.find((u) => u.id === rawTweet.author_id);
    if (!author)
      throw new RawTweetParseError(`No author information found in tweet! - ${JSON.stringify(rawTweet, null, 2)}`);

    // Parse location
    let tweetLocation: Tweet['location'] | undefined;
    if (rawTweet.geo)
      tweetLocation = {
        place_id: rawTweet.geo?.place_id,
        type: rawTweet.geo?.coordinates?.type,
        coordinates: rawTweet.geo?.coordinates?.coordinates,
      };

    const parsedTweet: Tweet = {
      id: rawTweet.id,
      user_id: rawTweet.author_id,
      username: author.username,
      user_name: author.name,
      user_followers: author.public_metrics?.followers_count || 0,
      user_following: author.public_metrics?.following_count || 0,
      user_tweets: author.public_metrics?.tweet_count || 0,
      user_listed: author.public_metrics?.listed_count || 0,
      user_verified: author.verified,
      text: rawTweet.text,
      created_at: rawTweet.created_at,
      annotations: rawTweet.entities?.annotations?.map((a) => ({
        probability: a.probability,
        type: a.type,
        text: a.normalized_text,
      })),
      mentions: rawTweet.entities?.mentions?.map((m) => m.username),
      cashtags: rawTweet.entities?.cashtags?.map((c) => c.tag),
      hashtags: rawTweet.entities?.hashtags?.map((h) => h.tag),
      urls: rawTweet.entities?.urls?.map((u) => u.url),
      location: tweetLocation,
      lang: rawTweet.lang,
      source: rawTweet.source,
      rules: rawTweetRules ? rawTweetRules.map((rule) => rule.tag) : [],
    };

    // Assert mandatory fields have a value
    tweetMandatoryFields.forEach((key) => {
      if (parsedTweet[key] === undefined)
        throw new RawTweetParseError(`No ${key} information found in tweet; skipping...`);
    });

    const validatedTweet = parsedTweet as Tweet;
    return validatedTweet;
  } catch (err) {
    if (err instanceof RawTweetParseError) logger.debug(`Ignoring tweet due to parse error: ${err.message}`);
    else logger.warning('Ignoring tweet due to unknown error', { error: err });
    return undefined;
  }
};

export const zero = 0;

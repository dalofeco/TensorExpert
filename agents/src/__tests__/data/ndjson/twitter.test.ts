import fs from 'fs';
import path from 'path';
import { path_config } from '../../../config/env';
import twitterNdjson from '../../../data/ndjson/twitter';
import { Tweet } from '../../../twitter';

describe('twitter ndjson stream', () => {
  test('write 100 tweets to ndjson', async () => {
    const samples = 100;

    const sessionNow = new Date(2020, 11, 1, 5, 0);
    const year = sessionNow.getFullYear();
    const month = (sessionNow.getMonth() + 1).toString().padStart(2, '0');
    const day = sessionNow.getDate().toString().padStart(2, '0');
    const sessionName = `session-${year}${month}${day}`;
    const tag = 'tested';
    const twitterNdjsonHelper = await twitterNdjson(tag);
    const filename = `twitter-${tag}.ndjson`;

    // TODO: Find better samples for testing
    for (let i = 0; i < samples; i += 1) {
      const tweet: Tweet = {
        id: 'supercoolid',
        created_at: sessionNow.toISOString(),
        text: 'Super cool body',
        user_tweets: 12,
        user_followers: 100,
        user_id: 'adeafa',
        user_following: 21,
        user_listed: 23,
        user_name: 'eianpofgea',
        user_verified: true,
        username: 'oooops',
        rules: ['cool-rule'],
      };
      // eslint-disable-next-line no-await-in-loop
      await twitterNdjsonHelper.addTweet(tweet);
    }

    // await wait(10 * samples); // 10 ms per sample

    await twitterNdjsonHelper.close();

    const sessionPath = path.join(path_config.ndjson_data, sessionName);
    const tweetsPath = path.join(sessionPath, filename);

    const tweetsFile = fs.openSync(tweetsPath, 'r');
    const content = tweetsFile.toString();
    expect(content).toBeTruthy();
    content.split('\n').forEach((line) => JSON.parse(line));
  });
});

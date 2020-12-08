import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import ndjson from 'ndjson';
import { obj as PumpifyObject } from 'pumpify';
import { path_config } from '../../../config/env';
import twitterNdjson from '../../../data/ndjson/twitter';
import { Tweet } from '../../../twitter';

const sessionNow = new Date(2020, 11, 1, 5, 0);
const year = sessionNow.getFullYear();
const month = (sessionNow.getMonth() + 1).toString().padStart(2, '0');
const day = sessionNow.getDate().toString().padStart(2, '0');
const sessionName = `session-${year}${month}${day}`;
const tag = 'tested';
const filename = `twitter-${tag}.ndjson`;
const sessionPath = path.join(path_config.ndjson_data, sessionName);
const tweetsPath = path.join(sessionPath, filename);

describe('twitter ndjson stream', () => {
  beforeEach(() => {
    if (fs.existsSync(tweetsPath)) fs.unlinkSync(tweetsPath);
  });

  afterAll(() => {
    if (fs.existsSync(tweetsPath)) fs.unlinkSync(tweetsPath);
  });

  test('write 100 tweets to ndjson', async () => {
    // Define number of samples
    const samples = 100;

    // Define number of assertions ( 10 for each tweet )
    expect.assertions(samples * 10);

    // Define twitter ndjson stream helper
    const twitterNdjsonHelper = await twitterNdjson(tag);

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

    // Close twitter ndjson stream and finish write
    await twitterNdjsonHelper.close();

    // Define read stream and gunzip
    const ndjsonFileStream = fs.createReadStream(tweetsPath);
    const gunzip = zlib.createGunzip();

    // Validate file contents
    return new Promise((resolve, reject) => {
      const test_pipeline = new PumpifyObject(ndjsonFileStream, gunzip, ndjson.parse());

      test_pipeline.on('data', (data) => {
        expect(data.id).toMatch('supercoolid');
        expect(data.created_at).toMatch(sessionNow.toISOString());
        expect(data.text).toMatch('Super cool body');
        expect(data.user_followers).toBe(100);
        expect(data.user_id).toMatch('adeafa');
        expect(data.user_listed).toBe(23);
        expect(data.user_name).toMatch('eianpofgea');
        expect(data.user_verified).toBe(true);
        expect(data.username).toMatch('oooops');
        expect(data.rules.length).toBe(1);
      });

      test_pipeline.on('error', (err) => {
        reject(err);
      });

      test_pipeline.on('end', () => {
        resolve();
      });
    });
  });
});

import * as TwitterRules from '../../twitter/rules';

describe('twitter stream filtering rules', () => {
  jest.mock('../../config/api', () => {
    return {
      TwitterAPI: {
        base_uri: 'https://api.twitter.com',
        bearer_token: `Bearer: ${process.env.TWITTER_BEARER_TOKEN || ''}`,
        endpoints: {
          stream: '/2/tweets/search/stream',
          rules: '/2/tweets/search/stream/rules?dry_run=true',
        },
      },
    };
  });

  test('add rule', () => {
    return expect(TwitterRules.addRules([{ value: 'testrule', tag: 'dada-dodo' }])).resolves.toBeUndefined();
  });

  test('get rules', () => {
    return TwitterRules.getRules().then((rules) => {
      expect(typeof rules).toMatch('object');
    });
  });

  test('verify rules', () => {
    return expect(TwitterRules.verifyRules()).resolves.toBeUndefined();
  });
});

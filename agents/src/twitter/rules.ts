import { TwitterApiError } from '.';
import { TwitterApiConfig } from '../config/api';
import { WinstonModuleLog } from '../config/winston';
import { TESystemError } from '../error';
import TwitterAxios from './axios';

// Define module logger
const logger = WinstonModuleLog('twitter.rules');

interface TwitterFilterRule {
  id?: string;
  value: string;
  tag?: string;
}

const worldNewsUsers = [
  'AP',
  'WSJ',
  'BBCWorld',
  'BBCNews',
  'bbcbreaking',
  'CNN', // cnn
  'cnni', // international cnn
  'cnnbrk', // breaking news
  'nytimes',
  'washingtonpost',
  'WhiteHouse',
  'FoxNews',
  'NNSANews',
  'OANN',
  'VICE',
  'VICEnews',
  'abcWNN',
  'guardiannews',
  'ABC',
  'UN_News_Centre',
  'CBCNews',
  'WSJbusiness',
  'TheHackersNews',
  'BBCScienceNews',
];

const ethereumUsers = [
  'ethereum', // ethereum
  'VitalikButerin', // the guy
  'BlockFiZac', // blockfi ceo
  'ethereumJoseph',
  'gavofyork',
  'koeppelmann',
  'evan_van_ness', // weekinethereum.com newsletter for dev updates
  'blockfi',
  'Consensys',
];

const cryptoExchangeUsers = [
  'coinbase',
  'coinbasepro',
  'CoinbaseSupport',
  'HuobiGlobal',
  'binance',
  'krakenfx',
  'BithumbGlobal',
  'bitfinex',
  'Bitstamp',
  'BitstampSupport',
  'bittrexexchange',
  'idexio',
  'kucoin',
];

const cryptoProjectUsers = [
  // crypto teams
  'LTCFoundation', // litecoin
  'chainlink',
  'CardanoStiftung', // cardano
  'omgnetworkhq',
  'AttentionToken',
  'ripple',
  'StellarOrg', // stellar
  'OrchidProtocol', // oxt
  'block_one_', // eos
  'AugurProject',
  'monero',
  'Tronfoundation',
  'eth_classic',
  'decredproject',
  'Algorand',
  'nano',
  'liskhq',
  'decentraland',
  'Bancor',
  'district0x',
  '"blockchain.com"',

  // defi
  'MakerDAO',
  'compoundfinance',
  '0xProject',
  'UniswapProtocol',
];

const cryptoInfluencerUsers = [
  'bitcoin', // bitcoin
  'SatoshiLite', // litecoin creator

  // influencers
  'aantonop', // global blockchain ambassador
  'cz_binance', // binance ceo
  'officialmcafee', // mcaffee is crazy
  'naval',
  'rogerkver', // the bch guy
  'justinsuntron', // tron foundation
  'erikvoorhees',
  'brian_armstrong',
  'NickSzabo4',
  'kevinrose',
  'cdixon',
  'tuurdemeester',
  'whalepanda',
  'apompliano',
  'lopp',
  'barrysilbert',
  'adam3us',
  'venturecoinist',
];

const cryptoNewsUsers = [
  // crypto news
  'BitcoinMagazine', // magazine stuff
  'BTCTN', // news
  'CoinMarketCap', // best source of market cap
  'Cointelegraph', // crypto news
  'ForbesCrypto', // forbes crypto
  'crypto', // bloomberg crypto
  'web3foundation',
];

// const cryptoKeywords = [
//   'crypto',
//   'cryptocurrency',
//   'crypto-currency',
//   'blockchain',
//   'bitcoin',
//   'ethereum',
//   'stellar',
//   'litecoin',
//   'decentralized',
//   'defi',
//   'decentralized finance',
//   'decentralized token',
//   'decentralized exchange',
//   'crypto revolution',
//   'crypto bubble',
// ];

// const cryptoHashtags = [
//   'ethereum',
//   'eth2',
//   'casper',
//   'proofofstake',
//   'vitalikbuterin',
//   'defi',
//   'cryptocurrency',
//   'bitcoin',
//   'ripple',
//   'stellar',
//   'lightningnetwork',
//   'web3',
//   'web3js',
//   'defi',
//   'crypto',
//   'blockchain',
//   'forex',
//   'money',
//   'bitcoinmining',
//   'trading',
//   'bitcoinnews',
//   'stocks',
//   'hodl',
//   'altcoin',
//   'mining',
//   'altcoios',
//   'finance',
//   'cryptonews',
//   'cryptotrading',
//   'cryptocurrencies',
//   'forextrader',
//   'trader',
// ];

// Query builder utility for twitter rule building
const qb = {
  from: (values: string[]): string[] => values.map((u) => `from:${u}`),
  to: (values: string[]): string[] => values.map((u) => `to:${u}`),
  hashtag: (values: string[]): string[] => values.map((h) => `#${h}`),
  or: (values: string[]): string => values.join(' OR '),
  sample: (q: string, sample: string | number): string => `(${q}) sample:${sample}`,
  verified: (q: string): string => q.concat(' is:verified'),
};

// Define sample sizes in percentages
// const SampleSizes = {
//   userReply: 2,
//   hashtag: 1,
//   keyword: 1,
// };

const WorldNewsUserRule: TwitterFilterRule = {
  value: qb.or(qb.from(worldNewsUsers)),
  tag: 'world-news-user',
};

// const WorldNewsUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.to(worldNewsUsers)), SampleSizes.userReply),
//   tag: 'world-news-user-reply',
// };

const EthereumUserRule: TwitterFilterRule = {
  value: qb.or(qb.from(ethereumUsers)),
  tag: 'ethereum-user',
};

// const EthereumUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.to(ethereumUsers)), SampleSizes.userReply),
//   tag: 'ethereum-user-reply',
// };

const CryptoExchangeUserRule: TwitterFilterRule = {
  value: qb.or(qb.from(cryptoExchangeUsers)),
  tag: 'crypto-exchange-user',
};

// const CryptoExchangeUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.to(cryptoExchangeUsers)), SampleSizes.userReply),
//   tag: 'crypto-exchange-user-reply',
// };

const CryptoInfluencerUserRule: TwitterFilterRule = {
  value: qb.or(qb.from(cryptoInfluencerUsers)),
  tag: 'crypto-influencer-user',
};

// const CryptoInfluencerUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.to(cryptoInfluencerUsers)), SampleSizes.userReply),
//   tag: 'crypto-influencer-user-reply',
// };

const CryptoNewsUserRule: TwitterFilterRule = {
  value: qb.or(qb.from(cryptoNewsUsers)),
  tag: 'crypto-news-user',
};

// const CryptoNewsUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.from(cryptoNewsUsers)), SampleSizes.userReply),
//   tag: 'crypto-news-user-reply',
// };

const CryptoProjectUserRule: TwitterFilterRule = {
  value: qb.or(qb.from(cryptoProjectUsers)),
  tag: 'crypto-project-user',
};

// const CryptoProjectUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.from(cryptoProjectUsers)), SampleSizes.userReply),
//   tag: 'crypto-project-user-reply',
// };

// const CryptoKeywordRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(cryptoKeywords), SampleSizes.keyword),
//   tag: 'crypto-keyword',
// };
// const CryptoHashtagRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.hashtag(cryptoHashtags)), SampleSizes.hashtag),
//   tag: 'crypto-hashtag',
// };

const AllRules = [
  WorldNewsUserRule,
  // WorldNewsUserReplyRule,
  EthereumUserRule,
  // EthereumUserReplyRule,
  CryptoExchangeUserRule,
  // CryptoExchangeUserReplyRule,
  CryptoInfluencerUserRule,
  // CryptoInfluencerUserReplyRule,
  CryptoNewsUserRule,
  // CryptoNewsUserReplyRule,
  CryptoProjectUserRule,
  // CryptoProjectUserReplyRule,
  // CryptoKeywordRule,
  // CryptoHashtagRule,
];

AllRules.forEach((rule) => {
  if (rule.value.length > 512)
    throw new TESystemError(`Rule ${rule.tag} too long (${rule.value.length} out of max 512)`);
});

/**
 * Add filter rules to Twitter Stream API
 * @param {TwitterFilterRule[]} rules   rule definitions to add
 * @returns {Promise<void>}
 */
export const addRules = (rules: TwitterFilterRule[]): Promise<void> => {
  const body = {
    add: [...rules],
  };
  return TwitterAxios(TwitterApiConfig.endpoints.filter.bearerToken)
    .post(TwitterApiConfig.endpoints.filter.rules, body)
    .then((res) => {
      if (res.status !== 201)
        throw new TwitterApiError(
          `Failed to add rules ${res.data?.meta?.summary?.not_created} (status ${res.status} - ${
            res.statusText
          }): ${JSON.stringify(rules, null, 2)}`,
        );
      logger.info(`Added ${rules.length} rules to Twitter stream filters`);
    })
    .catch((err) => {
      logger.error(`An error ocurred adding rules: ${JSON.stringify(rules, null, 2)}`, { error: err });
      throw err;
    });
};

/**
 * Delete filter rules from Twitter Stream API
 * @param {string[]} ruleIDs  list of unique rule ids to remove
 */
export const deleteRules = (ruleIDs: string[]): Promise<void> => {
  const body = {
    delete: {
      ids: [...ruleIDs],
    },
  };

  return TwitterAxios(TwitterApiConfig.endpoints.filter.bearerToken)
    .post(TwitterApiConfig.endpoints.filter.rules, body)
    .then(() => logger.info(`Deleted ${ruleIDs.length} rules from Twitter stream filters`))
    .catch((err) => {
      logger.error('An error ocurred removing rules', { error: err });
      throw err;
    });
};

/**
 * Get all registered filter rules from Twitter API
 */
export const getRules = (): Promise<TwitterFilterRule[]> => {
  return TwitterAxios(TwitterApiConfig.endpoints.filter.bearerToken)
    .get(TwitterApiConfig.endpoints.filter.rules)
    .then((res) => (res.data.data || []) as TwitterFilterRule[])
    .catch((err) => {
      logger.error('An error occurred getting rules', { error: err });
      throw err;
    });
};

/**
 * Verify that all rules are registered in Twitter API
 */
export const verifyRules = async (): Promise<void> => {
  logger.debug('Started verification of twitter filtering rules');

  // Get existing rules
  const existingRules = await getRules();
  logger.debug(`Found ${AllRules.length} local rule definitions`);
  logger.debug(`Found ${existingRules.length} remote rule definitions`);

  // Define rules to make modifications to
  const rulesToDelete: string[] = [];
  const rulesToAdd: TwitterFilterRule[] = [];

  // Get list of values for all rules
  const allRuleValues = AllRules.map((r) => r.value);
  const existingRuleValues = existingRules.map((r) => r.value);

  // Find rules values in Twitter API not in local definitions
  existingRules.forEach((existingRule) => {
    if (!allRuleValues.includes(existingRule.value)) rulesToDelete.push(existingRule.id as string);
  });

  // Find rules in local definitions not in Twitter API
  AllRules.forEach((rule) => {
    if (!existingRuleValues.includes(rule.value)) rulesToAdd.push(rule);
  });

  // Delete rules
  if (rulesToDelete.length > 0) {
    logger.info(`Deleting ${rulesToDelete.length} rules...`);
    await deleteRules(rulesToDelete);
  }

  // Add rules
  if (rulesToAdd.length > 0) {
    logger.info(`Adding ${rulesToAdd.length} rules...`);
    await addRules(rulesToAdd);
  }

  logger.info('Twitter stream filtering rules verification successful');
};

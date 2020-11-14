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

const users = [
  'ethereum',
  'bitcoin',
  'LTCFoundation',
  'BitcoinMagazine',
  'BTCTN',
  'CoinMarketCap',
  'Cointelegraph',
  'StellarOrg',
  'VitalikButerin',
  'aantonop',
  'ethereumJoseph',
  'gavofyork',
  'koeppelmann',
  'evan_van_ness',
  'MessariCrypto',
  'officialmcafee',
  'SatoshiLite',
  'rogerkver',
  'cdixon',
  'cz_binance',
];

const cryptoKeywords = [
  'crypto',
  'cryptocurrency',
  'crypto-currency',
  'blockchain',
  'bitcoin',
  'ethereum',
  'stellar',
  'litecoin',
  'decentralized',
  'defi',
  'decentralized finance',
  'decentralized token',
  'decentralized exchange',
  'crypto revolution',
  'crypto bubble',
];

const cryptoHashtags = [
  'cryptocurrency',
  'bitcoin',
  'ethereum',
  'ripple',
  'stellar',
  'lightningnetwork',
  'eth2',
  'web3',
  'web3js',
  'defi',
  'crypto',
  'blockchain',
  'forex',
  'money',
  'bitcoinmining',
  'trading',
  'bitcoinnews',
  'stocks',
  'hodl',
  'altcoin',
  'mining',
  'altcoios',
  'finance',
  'cryptonews',
  'cryptotrading',
  'cryptocurrencies',
  'forextrader',
  'trader',
];

const CryptoUserRule: TwitterFilterRule = {
  value: users.map((u) => `from:${u}`).join(' OR '),
  tag: 'crypto-user',
};
const CryptoUserReplyRule: TwitterFilterRule = {
  value: users.map((u) => `to:${u}`).join(' OR '),
  tag: 'crypto-user-reply',
};
const CryptoUserMentionRule: TwitterFilterRule = {
  value: users.map((u) => `@${u}`).join(' OR '),
  tag: 'crypto-user-mention',
};
const CryptoKeywordRule: TwitterFilterRule = {
  value: cryptoKeywords.join(' OR '),
  tag: 'crypto-keyword',
};
const CryptoHashtagRule: TwitterFilterRule = {
  value: cryptoHashtags.map((h) => `#${h}`).join(' OR '),
  tag: 'crypto-hashtag',
};

const AllRules = [CryptoUserRule, CryptoUserReplyRule, CryptoUserMentionRule, CryptoKeywordRule, CryptoHashtagRule];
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
  return TwitterAxios.post(TwitterApiConfig.endpoints.rules, body)
    .then((res) => {
      if (res.status !== 201)
        throw new TwitterApiError(
          `Failed to add rules (status ${res.status} - ${res.statusText}): ${JSON.stringify(rules, null, 2)}`,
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

  return TwitterAxios.post(TwitterApiConfig.endpoints.rules, body)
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
  return TwitterAxios.get(TwitterApiConfig.endpoints.rules)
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

  // Add rules
  if (rulesToAdd.length > 0) {
    logger.info(`Adding ${rulesToAdd.length} rules...`);
    await addRules(rulesToAdd);
  }

  // Delete rules
  if (rulesToDelete.length > 0) {
    logger.info(`Deleting ${rulesToDelete.length} rules...`);
    await deleteRules(rulesToDelete);
  }

  logger.info('Twitter stream filtering rules verification successful');
};

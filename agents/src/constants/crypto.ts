/**
 * crypto.ts by Dalofeco
 *
 * This file contains constant definitions of crypto related matters.
 */

export const CurrencyPairs = {
  // Coinbase
  BTC_USD: 'BTC-USD',
  BTC_EUR: 'BTC-EUR',
  BTC_GBP: 'BTC-GBP',

  ETH_BTC: 'ETH-BTC',
  ETH_USD: 'ETH-USD',
  ETH_EUR: 'ETH-EUR',
  ETH_GBP: 'ETH-GBP',
  ETH_DAI: 'ETH-DAI',
  ETH_USDC: 'ETH-USDC',

  LTC_BTC: 'LTC-BTC',
  LTC_USD: 'LTC-USD',
  LTC_EUR: 'LTC-EUR',
  LTC_GBP: 'LTC-GBP',

  // Other stuff
  ALGO_USD: 'ALGO-USD',
  ALGO_EUR: 'ALGO-EUR',
  ALGO_GBP: 'ALGO-GBP',

  ATOM_BTC: 'ATOM-BTC',
  ATOM_USD: 'ATOM-USD',

  BCH_BTC: 'BCH-BTC',
  BCH_USD: 'BCH-USD',
  BCH_EUR: 'BCH-EUR',
  BCH_GBP: 'BCH-GBP',

  COMP_BTC: 'COMP-BTC',
  COMP_USD: 'COMP-USD',

  DAI_USD: 'DAI-USD',
  DAI_USDC: 'DAI-USDC',

  DASH_BTC: 'DASH-BTC',
  DASH_USD: 'DASH-USD',

  EOS_BTC: 'EOS-BTC',
  EOS_ETH: 'EOS-ETH',
  EOS_USD: 'EOS_USD',
  EOS_EUR: 'EOS_EUR',

  ETC_BTC: 'ETC-BTC',
  ETC_USD: 'ETC_USD',
  ETC_EUR: 'ETC_EUR',
  ETC_GBP: 'ETC_GBP',

  LINK_ETH: 'LINK-ETH',
  LINK_USD: 'LINK-USD',
  LINK_EUR: 'LINK-EUR',
  LINK_GBP: 'LINK-GBP',

  MKR_BTC: 'MKR-BTC',
  MKR_USD: 'MKR-USD',

  NMR_BTC: 'NMR-BTC',
  NMR_USD: 'NMR-USD',
  NMR_EUR: 'NMR-EUR',
  NMR_GBP: 'NMR-GBP',

  OMG_BTC: 'OMG-BTC',
  OMG_ETH: 'OMG-ETH',
  OMG_USD: 'OMG-USD',
  OMG_EUR: 'OMG-EUR',
  OMG_GBP: 'OMG-GBP',

  OXT_USD: 'OXT-USD',

  REP_BTC: 'REP-BTC',
  REP_USD: 'REP-USD',

  ZEC_BTC: 'ZEC-BTC',

  XLM_BTC: 'XLM-BTC',
  XLM_USD: 'XLM-USD',
  XLM_ETH: 'XLM-ETH',

  XMR_BTC: 'XMR-BTC', // b
  XMR_ETH: 'XMR-ETH', // b

  XRP_BTC: 'XRP-BTC',
  XRP_ETH: 'XRP-ETH',

  XTZ_BTC: 'XTZ-BTC',
  XTZ_USD: 'XTZ-USD',
  XTZ_EUR: 'XTZ-EUR',
  XTZ_GBP: 'XTZ-GBP',

  // Kucoin
  XYO_BTC: 'XYO-BTC',
  XYO_ETH: 'XYO-ETH',

  ZRX_BTC: 'ZRX-BTC',
  ZRX_ETH: 'ZRX-ETH',
  ZRX_USD: 'ZEX-USD',
  ZRX_EUR: 'ZEX-EUR',

  // Binance
  ADA_BTC: 'ADA-BTC',
  ADA_ETH: 'ADA-ETH',

  BAT_BTC: 'BAT-BTC',
  BAT_ETH: 'BAT-ETH',

  BNB_USDT: 'BNB-USDT',
  BNB_BTC: 'BNB-BTC',
  BNB_ETH: 'BNB-ETH',

  ENG_BTC: 'ENG-BTC',
  ENG_ETH: 'ENG-ETH',

  IOTA_BTC: 'IOTA-BTC',
  IOTA_ETH: 'IOTA-ETH',

  LINK_BTC: 'LINK-BTC',
  // LINK_ETH: "LINK-ETH",

  LSK_BTC: 'LSK-BTC',
  LSK_ETH: 'LSK-ETH',

  // LTC_BTC: "LTC-BTC",
  LTC_ETH: 'LTC-ETH',

  MANA_BTC: 'MANA-BTC',
  MANA_ETH: 'MANA-ETH',

  NANO_BTC: 'NANO-BTC',
  NANO_ETH: 'NANO-ETH',

  RCN_BTC: 'RCN-BTC',
  RCN_ETH: 'RCN-ETH',

  STEEM_BTC: 'STEEM-BTC',
  STEEM_ETH: 'STEEM-ETH',

  TRX_BTC: 'TRX-BTC',
  TRX_ETH: 'TRX-ETH',

  VIBE_BTC: 'VIBE-BTC',
  VIBE_ETH: 'VIBE-ETH',

  WAVES_USDT: 'WAVES-USDT',
  WAVES_BTC: 'WAVES-BTC',
  WAVES_ETH: 'WAVES-ETH',
};

export const Exchanges = {
  COINBASE: {
    name: 'COINBASE',
  },

  BINANCE: {
    name: 'BINANCE',
    currencyPairs: [
      CurrencyPairs.ETH_BTC,
      CurrencyPairs.ADA_BTC,
      CurrencyPairs.ADA_ETH,
      CurrencyPairs.BAT_BTC,
      CurrencyPairs.BAT_ETH,
      CurrencyPairs.BNB_USDT,
      CurrencyPairs.BNB_BTC,
      CurrencyPairs.BNB_ETH,
      CurrencyPairs.ENG_BTC,
      CurrencyPairs.ENG_ETH,
      CurrencyPairs.EOS_BTC,
      CurrencyPairs.EOS_ETH,
      CurrencyPairs.LINK_BTC,
      CurrencyPairs.LINK_ETH,
      CurrencyPairs.LSK_BTC,
      CurrencyPairs.LSK_ETH,
      CurrencyPairs.LTC_BTC,
      CurrencyPairs.LTC_ETH,
      CurrencyPairs.MANA_BTC,
      CurrencyPairs.MANA_ETH,
      CurrencyPairs.NANO_BTC,
      CurrencyPairs.NANO_ETH,
      CurrencyPairs.OMG_BTC,
      CurrencyPairs.OMG_ETH,
      CurrencyPairs.WAVES_USDT,
      CurrencyPairs.WAVES_BTC,
      CurrencyPairs.WAVES_ETH,
      CurrencyPairs.XLM_BTC,
      CurrencyPairs.XLM_ETH,
      CurrencyPairs.XRP_BTC,
      CurrencyPairs.XRP_ETH,
      CurrencyPairs.XMR_BTC,
      CurrencyPairs.XMR_ETH,
    ],
  },

  KUCOIN: {
    name: 'KUCOIN',
    currencyPairs: [CurrencyPairs.XYO_BTC, CurrencyPairs.XYO_ETH],
  },
};

export const MediaSources = {
  RSS: {
    COINDESK: {
      name: 'CoinDesk',
      rss_url: 'https://feeds.feedburner.com/CoinDesk',
      url: 'https://www.coindesk.com',
    },

    CCN: {
      name: 'CCN',
      rss_url: 'https://www.ccn.com/feed',
      url: 'https://www.ccn.com',
    },

    COINTELEGRAPH: {
      name: 'CoinTelegraph',
      rss_url: 'https://cointelegraph.com/rss/tag/blockchain',
      url: 'https://www.cointelegraph.com',
    },

    BTCWIRES: {
      name: 'BTCWires',
      rss_url: 'https://www.btcwires.com/feed',
      url: 'https://www.btcwires.com',
    },
  },
};

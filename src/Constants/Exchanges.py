'''
Exchanges.py by Dalofeco

This file defines the supported exchanges and their currency pairs.

March 2018
'''

from Constants import CurrencyPairs

Exchanges = {
    'COINBASE': {
        'name': "COINBASE",
        'currencyPairs': [CurrencyPairs.BTC_USD, 
                        CurrencyPairs.ETH_USD,
                        CurrencyPairs.ETH_BTC,
                        CurrencyPairs.LTC_USD,
                        CurrencyPairs.LTC_BTC,
                        CurrencyPairs.BCH_USD,
                        CurrencyPairs.BCH_BTC,
                        CurrencyPairs.DASH_USD,
                        CurrencyPairs.DASH_BTC,
                        CurrencyPairs.ETH_DAI,
                        CurrencyPairs.LINK_USD,
                        CurrencyPairs.LINK_ETH,
                        CurrencyPairs.XTZ_USD,
                        CurrencyPairs.XTZ_BTC,
                        CurrencyPairs.ZEC_BTC]
    },
    
    'BINANCE': {
        'name': "BINANCE",
        'currencyPairs': [CurrencyPairs.ETH_BTC,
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
                         CurrencyPairs.XMR_ETH]
    },

    "KUCOIN": {
        'name': "KUCOIN",
        'currencyPairs': [CurrencyPairs.XYO_BTC,
                          CurrencyPairs.XYO_ETH]
    }
}
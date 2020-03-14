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
                        CurrencyPairs.LTC_USD,
                        CurrencyPairs.ETH_BTC,
                        CurrencyPairs.LTC_BTC]
    },
    
    'BINANCE': {
        'name': "BINANCE",
        'currencyPairs': [CurrencyPairs.ETH_BTC,
                         CurrencyPairs.ADA_BTC,
                         CurrencyPairs.ADA_ETH,
                         CurrencyPairs.BAT_BTC,
                         CurrencyPairs.BAT_ETH,
                         CurrencyPairs.ENG_BTC,
                         CurrencyPairs.ENG_ETH,
                         CurrencyPairs.EOS_BTC,
                         CurrencyPairs.EOS_ETH,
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
                         CurrencyPairs.XLM_BTC,
                         CurrencyPairs.XLM_ETH,
                         CurrencyPairs.XRP_BTC,
                         CurrencyPairs.XRP_ETH]
    },

    "KUCOIN": {
        'name': "KUCOIN",
        'currencyPairs': [CurrencyPairs.XYO_BTC,
                          CurrencyPairs.XYO_ETH]
    }
}
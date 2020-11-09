'''
crypto.py by Dalofeco

This file contains constant definitions of crypto related matters. 
'''

class CurrencyPairs:

    # Coinbase
    BTC_USD = "BTC-USD"
    ETH_USD = "ETH-USD"
    ETH_BTC = "ETH-BTC"
    LTC_USD = "LTC-USD"
    LTC_BTC = "LTC-BTC"

    BCH_USD = "BCH-USD"
    BCH_BTC = "BCH-BTC"
    DASH_USD = "DASH-USD"
    DASH_BTC = "DASH-BTC"
    ETH_DAI = "ETH-DAI"
    LINK_USD = "LINK-USD"
    LINK_ETH = "LINK-ETH"
    XTZ_USD = "XTZ-USD"
    XTZ_BTC = "XTZ-BTC"
    ZEC_BTC = "ZEC-BTC"


    # Binance
    ADA_BTC = "ADA-BTC"
    ADA_ETH = "ADA-ETH"

    BAT_BTC = "BAT-BTC"
    BAT_ETH = "BAT-ETH"

    BNB_USDT = "BNB-USDT"
    BNB_BTC = "BNB-BTC"
    BNB_ETH = "BNB-ETH"

    ENG_BTC = "ENG-BTC"
    ENG_ETH = "ENG-ETH"

    EOS_BTC = "EOS-BTC"
    EOS_ETH = "EOS-ETH"

    IOTA_BTC = "IOTA-BTC"
    IOTA_ETH = "IOTA-ETH"

    LINK_BTC = "LINK-BTC"
    LINK_ETH = "LINK-ETH"

    LSK_BTC = "LSK-BTC"
    LSK_ETH = "LSK-ETH"

    LTC_BTC = "LTC-BTC"
    LTC_ETH = "LTC-ETH"

    MANA_BTC = "MANA-BTC"
    MANA_ETH = "MANA-ETH"

    NANO_BTC = "NANO-BTC"
    NANO_ETH = "NANO-ETH"

    OMG_BTC = "OMG-BTC"
    OMG_ETH = "OMG-ETH"

    RCN_BTC = "RCN-BTC"
    RCN_ETH = "RCN-ETH"

    STEEM_BTC = "STEEM-BTC"
    STEEM_ETH = "STEEM-ETH"

    TRX_BTC = "TRX-BTC"
    TRX_ETH = "TRX-ETH"

    VIBE_BTC = "VIBE-BTC"
    VIBE_ETH = "VIBE-ETH"

    WAVES_USDT = "WAVES-USDT"
    WAVES_BTC = "WAVES-BTC"
    WAVES_ETH = "WAVES-ETH"

    XLM_BTC = "XLM-BTC"
    XLM_ETH = "XLM-ETH"

    XMR_BTC = "XMR-BTC"
    XMR_ETH = "XMR-ETH"

    XRP_BTC = "XRP-BTC"
    XRP_ETH = "XRP-ETH"

    # Kucoin
    XYO_BTC = "XYO-BTC"
    XYO_ETH = "XYO-ETH"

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

MediaSources = {
    'RSS': {
        'COINDESK': {
            'name': "CoinDesk",
            'rss_url': "https://feeds.feedburner.com/CoinDesk",
            'url': "https://www.coindesk.com",
        },

        'CCN': {
            'name': "CCN",
            'rss_url': "https://www.ccn.com/feed",
            'url': "https://www.ccn.com",
        },
        
        'COINTELEGRAPH': {
            'name': "CoinTelegraph",
            'rss_url': "https://cointelegraph.com/rss/tag/blockchain",
            'url': "https://www.cointelegraph.com"
        },
        
        'BTCWIRES': {
            'name': "BTCWires",
            'rss_url': "https://www.btcwires.com/feed",
            'url': "https://www.btcwires.com"
        }
    }
}
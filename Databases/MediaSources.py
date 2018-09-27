'''
MediaSources.py by Dalofeco

This file defines the supported media sourcesa and their urls.
'''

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
            'name': "COINTELEGRAPH",
            'rss_url': "https://cointelegraph.com/rss/tag/blockchain",
            'url': "https://www.cointelegraph.com"
        },
        
        'BTCWIRES': {
            'name': "BTCWIRES",
            'rss_url': "https://www.btcwires.com/feed",
            'url': "https://www.btcwires.com"
        }
    }
}
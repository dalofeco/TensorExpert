'''
CoinDeskMediaAgent.py by Dalofeco

The CoinDeskMediaAgent class extends the MediaAgent class to specifically gather news
from the CoinDesk site and actively add to the database.

'''

import asyncio, feedparser
import datetime, time, re
from Agents.MediaAgent import MediaAgent
from utils.Logger import Logger
from utils import Safe


class CCNMediaAgent(MediaAgent):
    
    # Check for new data every 30 seconds
    _REFRESH_RATE = 60;
    
    # Define a unix epoch for latest entry checked
    _LATEST_ENTRY = 0
        
    
    # Constructor
    def __constructor__(self):
        
        # Define logger
        self.LOGGER = Logger("CCNMediaAgent");
        
        
    # Start connection to RSS feeds and active listening forever
    async def start(self):
        
        # Define the feed url
        feed_url = "https://www.ccn.com/feed"
        
        # Infinite loop
        while True:
            
            # Catch feed parsing exceptions
            try:
                
                # Parse RSS feed
                feed = feedparser.parse(feed_url)

                # Get number of feed entries - 1
                i = len(feed.entries) - 1

                # Iterate through each entry in reverse
                while (i >= 0):

                    # Parse the date into a datetime timestamp (unix epoch time)
                    timeID = round(datetime.datetime(
                        feed.entries[i]['published_parsed'][0],
                        feed.entries[i]['published_parsed'][1],
                        feed.entries[i]['published_parsed'][2],
                        feed.entries[i]['published_parsed'][3],
                        feed.entries[i]['published_parsed'][4],
                        feed.entries[i]['published_parsed'][5]
                    ).timestamp())

                    # If a new article appeared, try to add it
                    if (timeID > self._LATEST_ENTRY):

                        # Tags from entry
                        tags = []

                        # Iterate through tag objects 
                        for tagObject in feed.entries[i]['tags']:

                            # Save the term as the tag
                            tags.append(tagObject['term'])

                        # HTML formatted summary
                        htmlSummary = feed.entries[i]['summary']
                            
                        # Remove <> tags with regex
                        clean_html = re.compile( '<.*?>')
                        summary = re.sub(clean_html, '', htmlSummary)
                            
                        # Define the new entry object to store in database
                        newEntry = {
                            "title": feed.entries[i]['title'],
                            "author": feed.entries[i]['author'],
                            "summary": summary,
                            "tags": tags,
                            "url": feed.entries[i]['link'],
                            "published": feed.entries[i]['published'],
                            "_id": timeID
                        }

                        # Add new entry and check for failure
                        if (not self.mongoHelper.addEntry(newEntry)):

                            # Log error message
                            self.LOGGER.log("Failed to add new entry via MediaAgentMongoHelper", True)

                        # If successful log success
                        else:
                            
                            # Save latest entry's timeID
                            self._LATEST_ENTRY = timeID
                            
                            # Log success
                            self.LOGGER.log("New entry added to database")

                    else:
                        # Log msg
                        self.LOGGER.log("Skipped old news", False)


                    # Deduct 1 from reverse counter
                    i -= 1;
                    
                        
            # Catch exception
            except Exception as e:
                
                # Log exception
                self.LOGGER.log("Error occurred when parsing RSS feeds: " + str(e), True)
              
            # Sleep for timeout value
            await asyncio.sleep(self._REFRESH_RATE)
                
'''
FEED OBJECT STRUCTURE

feed
feed.entries: array of <entry> {
    published: published time string ('Mon, 24 Sep 2018 20:20:11 +0000')
    summary: summary string:
    title: title string
    author: author string
    title_detail: title object w technical details
    author_detail: author object w details
    guidislink
    summary_detail: summary object w technical details
    authors: authors list with object ({'name': })
    id: unique coindesk id (shortened url)
    tags: tags array of tag objects
    published_parsed: published date parsed
        tm_year
        tm_hour
        tm_min
        tm_sec
        tm_wday
        tm_yday
        tm_isdst
    links: article links object
    link: article link
}
    
feed.status: HTTP status number (200 OK)
feed.headers: HTTP headers
feed.updated: last update string ('Tue, 25 Sep 2018 02:20:02 GMT')
feed.href: url
feed.version: rss version (rss20)
feed.encoding: str ('UTF-8')
feed.etag: etag string
feed.updated_parsed: parsed struct of update time 
    tm_year
    tm_hour
    tm_min
    tm_sec
    tm_wday
    tm_yday
    tm_isdst
feed.bozo: (0) ?
feed.namespaces: some urls ?

feed.feed {
    language: language (en-US)
    title: title (coindesk)
    title_detail: (title object)
    subtitle: (leader in blockchain news)
    subtitle_detail: (subtitle object)
    generator_detail: (wordpress.org/?v=4.9.7)
    link: coindesk url
    links: all urls including rss
    image: img url
    updated: last updated str (Mon, 24 Sep 2018 21:28:39 +0000)
    generator: feed generator (wordpress.org/?v=4.9.7)
    feedburner_info:
    sy_updatefrequency: update frequency for feed (1)
}

'''

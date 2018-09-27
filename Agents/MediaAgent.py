'''
MediaAgent.py by Dalofeco

Declares a MediaAgent base class for media infomration gathering
that uses asynchronous functionalty with connection to a MediaMongoHelper 
instance for communication with MongoDB database.

'''

import asyncio
import datetime, time
import json, re
from Databases.MediaMongoHelper import MediaMongoHelper
from Databases.MediaSources import MediaSources
from utils.Logger import Logger

##### ----------------------------------------- #####
#####           MediaAgent Base Class           #####
##### ----------------------------------------- #####
#
# MediaAgent defines an "abstract" class with an
class MediaAgent():
    
    # Save id for latest entry
    _LATEST_ENTRY_ID = 0;
    
    #
    # Base constructor for all MediaAgent subclasses
    #
    def __init__(self, sourceName):
                
        # Make sure exchange and currency pair are acceptable
        if (sourceName not in MediaSources.keys()):
            raise Exception("Invalid media source supplied to MediaAgent")    
        
        # Mongo helper for all currency pairs
        self.mongoHelper = MediaMongoHelper(sourceName)
        
        # Call overridable constructor
        self.__constructor__()
    
    #
    # Overridable constructor function called by MediaAgent base constructor 
    # for subclass initialization
    #
    def __constructor__(self):
        # Override this method instead of overriding __init__ constructor 
        pass
    
    #
    # Asynchronous function that periodically restarts the service to avoid timeouts
    # 
    #   Parameters
    #       hours: <int> - num of hours to keep service running before restart
    #
    async def periodicRestart(self, hours):
        
        # Loop infinitely
        while True:
            
            # Sleep defined hours (in seconds), then stop
            time.sleep(60 * 60 * hours)
            self.stop()
            
            # Wait 5 seconds, and start agent
            time.sleep(5)
            self.start()
            
    
    def start(self):
        # Override this method 
        pass
        
    # Changes class variable to stop loop
    def stop(self):
        # Can override
        self.active = False
    
    
    # Boilerplate for adding entry
    def addEntry(self, entry):
        
        # Get time id for entry and add it to entry
        timeID = self.mongoHelper.getTimeID(entry['published'])
        entry['_id'] = timeID
        
        # Make sure it happened after
        if (self._LATEST_ENTRY_ID < int(timeID)):
            
            # Add new entry and check for failure
            if (not self.mongoHelper.addEntry(entry)):

                # Log error message
                self.LOGGER.log("Failed to add new entry", True)

            # If successful log success
            else:

                # Save latest entry's timeID
                self._LATEST_ENTRY = timeID

                # Log success
                self.LOGGER.log("New entry added to database.")

##### ----------------------------------------- #####
#####                CCN Media Agent            #####
##### ----------------------------------------- #####
#
# 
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
                    time = round(datetime.datetime(
                        feed.entries[i]['published_parsed'][0],
                        feed.entries[i]['published_parsed'][1],
                        feed.entries[i]['published_parsed'][2],
                        feed.entries[i]['published_parsed'][3],
                        feed.entries[i]['published_parsed'][4],
                        feed.entries[i]['published_parsed'][5],
                        tzinfo=datetime.timezone.utc,
                    ).timestamp())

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
                        "published": time,
                        "source": "CCN",
                    }

                    # Add newEntry via MediaAgent's addEntry (checks if new or old news) 
                    self.addEntry(newEntry)

                    # Deduct 1 from reverse counter
                    i -= 1;
                        
            # Catch exception
            except Exception as e:
                
                # Log exception
                self.LOGGER.log("Error occurred when parsing RSS feeds: " + str(e), True)
              
            # Sleep for timeout value
            await asyncio.sleep(self._REFRESH_RATE)
                

##### ----------------------------------------- #####
#####           CoinDesk Media Agent            #####
##### ----------------------------------------- #####
#
#   The CoinDeskMediaAgent class extends the MediaAgent 
#   class to specifically gather news from the CoinDesk
#   site and actively add to the database.
#
class CoinDeskMediaAgent(MediaAgent):
    
    # Check for new data every 30 seconds
    _REFRESH_RATE = 60;
    
    # Define a unix epoch for latest entry checked
    _LATEST_ENTRY = 0
        
    
    # Constructor
    def __constructor__(self):
        
        # Define logger
        self.LOGGER = Logger("CoinDeskMediaAgent");
        
        
    # Start connection to RSS feeds and active listening forever
    async def start(self):
        
        # Define the feed url
        feed_url = "https://feeds.feedburner.com/CoinDesk"
        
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

                    # Parse the date into a datetime
                    date = datetime.datetime(
                        feed.entries[i]['published_parsed'][0],
                        feed.entries[i]['published_parsed'][1],
                        feed.entries[i]['published_parsed'][2],
                        feed.entries[i]['published_parsed'][3],
                        feed.entries[i]['published_parsed'][4],
                        feed.entries[i]['published_parsed'][5],
                        tzinfo=datetime.timezone.utc,
                    );
                    
                    # Convert to timestamp (unix epoch time)
                    time = round(date.timestamp())
                    
                    # Tags from entry
                    tags = []

                    # Iterate through tag objects 
                    for tagObject in feed.entries[i]['tags']:

                        # Save the term as the tag
                        tags.append(tagObject['term'])

                    # Define the new entry object to store in database
                    newEntry = {
                        "title": feed.entries[i]['title'],
                        "author": feed.entries[i]['author'],
                        "summary": feed.entries[i]['summary'],
                        "tags": tags,
                        "url": feed.entries[i]['link'],
                        "published": time,
                        "source": "CoinDesk"
                    }
                        
                    # Call MediaAgent addEntry method (only adds if new)
                    self.addEntry(newEntry)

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

        
            
     
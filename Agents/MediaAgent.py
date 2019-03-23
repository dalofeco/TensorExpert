'''
MediaAgent.py by Dalofeco

Declares a MediaAgent base class for media infomration gathering
that uses asynchronous functionalty with connection to a MediaMongoHelper 
instance for communication with MongoDB database.

MediaAgent
  |--RSSMediaAgent
  |--TwitterMediaAgent (coming soon)
'''
import tornado

from Databases.MediaMongoHelper import MediaMongoHelper
from Constants.MediaSources import MediaSources
from Agents.Agent import Agent
from utils.Logger import Logger
import asyncio
import re
import datetime
import feedparser
from tornado import httpclient

# ----------------------------------------- #
#           MediaAgent Base Class           #
# ----------------------------------------- #
#
# MediaAgent defines an "abstract" class with an
class MediaAgent(Agent):
    
    #
    # Base constructor for MediaAgent subclasses
    #
    def __init__(self, sourceName):

        # Call superclass constructor
        super().__init__()
                
        # Make sure exchange and currency pair are acceptable
        if sourceName not in MediaSources['RSS'].keys():
            raise Exception("Invalid media source supplied to MediaAgent")    
        
        # Mongo helper for all currency pairs
        self.mongoHelper = MediaMongoHelper(sourceName)

        # Save id for latest entry
        self._LATEST_ENTRY_ID = 0

    async def run(self):
        # Override this method 
        pass
    
    #
    # Function for adding entry using the built in mongoHelper class
    # shared by all subclasses
    #
    #   Parameters: 
    #       entry: <object> - contains all values for entry
    #   Returns:
    #       success: <boolean>
    #
    async def addEntry(self, entry):
        
        # Success bool value
        success = False
        
        # Get time id for entry and add it to entry
        timeID = self.mongoHelper.getTimeID(entry['published'])
        entry['_id'] = timeID
        
        # Make sure it happened after
        if int(self._LATEST_ENTRY_ID) < int(timeID):
            
            # Add new entry and check for success
            if await self.mongoHelper.addEntry(entry):

                # Save latest entry's timeID
                self._LATEST_ENTRY_ID = timeID
                
                success = True
                
        return success


# ----------------------------------------- #
#             RSS Media Agent               #
# ----------------------------------------- #
#
# An extension of MediaAgent providing basic functionality
# for retrieving data from RSS feeds
#
class RSSMediaAgent(MediaAgent):

    # Check for new data every 360 seconds
    _REFRESH_RATE = 360
    
    # Define a unix epoch for latest entry checked
    _LATEST_ENTRY = 0
    
    #
    # Override base constructor from MediaAgent superclass
    #
    #   Parameters:
    #       sourceName: <string> - defines the RSS source to read from
    #
    def __init__(self, sourceName):

        # Call superclass constructor
        super().__init__(sourceName)

        # Save source name and feed url
        self.sourceName = MediaSources['RSS'][sourceName]['name']
        self.feed_url = MediaSources['RSS'][sourceName]['rss_url']
        
        # Define logger
        self.LOGGER = Logger("RSSMediaAgent-" + self.sourceName)
    
    #
    # Start connection to RSS feeds and active listening forever
    #   ( This function is called in its own thread by AgentManager )
    #
    async def run(self):

        # Run while active is set
        while self.active:

            httpClient = httpclient.AsyncHTTPClient()

            # Catch feed parsing exceptions
            try:

                # Log search msg
                self.LOGGER.log("{} - Searching...".format(self.sourceName))

                # Fetch rss feed
                response = await httpClient.fetch(self.feed_url)

                # Make sure response is valid
                if not (response.code == 200 and response.body):
                    self.LOGGER.logError("Invalid response (Code {}) from RSS feed: {}".format(str(response.code), str(response.body)))
                    raise Exception("Invalid response received from RSS feed")
                
                # Parse RSS feed
                feed = feedparser.parse(response.body)

                # Get number of feed entries - 1
                i = len(feed.entries) - 1

                # Iterate through each entry in reverse
                while i >= 0:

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
                    
                    # raw (maybe html, maybe utf8) format fields
                    rawTitle = feed.entries[i]['title']
                    rawAuthor = feed.entries[i]['author']
                    rawSummary = feed.entries[i]['summary']

                    # Remove <> tags with regex
                    clean_html = re.compile('<.*?>')
                    
                    # Clean html for raw fields
                    title = re.sub(clean_html, '', rawTitle)
                    author = re.sub(clean_html, '', rawAuthor)
                    summary = re.sub(clean_html, '', rawSummary)
                    
                    # Encode to bytes, and decode to ascii ignoring inconvertible characters
                    title = title.encode().decode('ascii', 'ignore')
                    author = author.encode().decode('ascii', 'ignore')
                    summary = summary.encode().decode('ascii', 'ignore')
                    
                    # Define empty tags array 
                    tags = []

                    # Iterate through tag objects in feed entry
                    for tagObject in feed.entries[i]['tags']:
                        
                        # Save raw tag
                        rawTag = tagObject['term']
                        
                        # Escape weird characters
                        tag = re.sub(clean_html, '', rawTag)
                        tag = tag.encode().decode('ascii', 'ignore')
                        
                        # Save the term as the tag
                        tags.append(tag)

                    # Define the new entry object to store in database
                    newEntry = {
                        "title": title,
                        "author": author,
                        "summary": summary,
                        "tags": tags,
                        "url": feed.entries[i]['link'],
                        "published": time,
                        "source": self.sourceName,
                    }

                    # Add newEntry via MediaAgent's addEntry (checks if new or old news)
                    if await self.addEntry(newEntry):
                    
                        # Log successful entry addition
                        self.LOGGER.log("Added new {} RSS entry".format(self.sourceName))

                    # Deduct 1 from reverse counter
                    i -= 1

                # Sleep for timeout value
                await asyncio.sleep(self._REFRESH_RATE)

            except tornado.httpclient.HTTPClientError as e:
                self.LOGGER.logException(e, "Error with [{}]".format(self.feed_url))
                await asyncio.sleep(30)

            # Catch exception
            except Exception as e:
                
                # Log exception
                self.LOGGER.logException(e, "Error occurred when parsing RSS feeds.")
                await asyncio.sleep(30)
        
        
    
                
'''
FEEDPARSER FEED OBJECT STRUCTURE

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

        
            
     
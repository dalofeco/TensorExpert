'''
MediaAgent.py by Dalofeco

Declares a MediaAgent base class for media information gathering
that uses asynchronous functionality with connection to a MediaInfluxDBHelper
instance for communication with InfluxDB database.

MediaAgent
  |--RSSMediaAgent
  |--TwitterMediaAgent (coming soon)
'''
import tornado
import logging

from Constants.Exceptions import InvalidRSSResponseException, RSSHTTPException
from Databases.InfluxDB.MediaInfluxDBHelper import MediaInfluxDBHelper
from Constants.MediaSources import MediaSources
from Agents.Agent import Agent
from utils.Logger import Logger
from tornado import httpclient
import asyncio
import datetime
import feedparser
import ssl
import re


SSL_CONTEXT = ssl.SSLContext()
SSL_CONTEXT.check_hostname = False
SSL_CONTEXT.verify_mode = ssl.CERT_NONE


# ----------------------------------------- #
#           MediaAgent Base Class           #
# ----------------------------------------- #
#
# MediaAgent defines an "abstract" class with an
class MediaAgent(Agent):
    
    #
    # Base constructor for MediaAgent subclasses
    #
    def __init__(self, source_name):

        # Call superclass constructor
        super().__init__()

        # Define a logger
        self.logger = logging.getLogger(__name__)
                
        # Make sure exchange and currency pair are acceptable
        if source_name not in MediaSources['RSS'].keys():
            raise Exception("Invalid media source supplied to MediaAgent")

        # Save the source name
        self.source = source_name
        
        # Mongo helper for all currency pairs
        self.media_helper = MediaInfluxDBHelper(source_name)

        # Save time for latest entry
        self._LATEST_ENTRY_TIME = 0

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
    async def add_media(self, entry):
        
        # Success bool value
        success = False
        
        # Get published time for entry
        published_time = float(entry['published'])

        # Make sure it happened after the latest
        if self._LATEST_ENTRY_TIME < published_time:
            
            # Add new entry and check for success
            if await self.media_helper.add_media(entry):

                summarized_title = str(entry['title'])
                if len(summarized_title) > 55:
                    summarized_title = summarized_title[0:55] + "..."

                # Log message
                self.logger.info("{} - Added RSS article: {}...".format(self.source, summarized_title))

                # Save latest entry's time
                self._LATEST_ENTRY_TIME = published_time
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

    # Check for new data every 5 minutes
    _REFRESH_RATE = 60 * 5
    
    # Define a unix epoch for latest entry checked
    _LATEST_ENTRY = 0
    
    #
    # Override base constructor from MediaAgent superclass
    #
    #   Parameters:
    #       sourceName: <string> - defines the RSS source to read from
    #
    def __init__(self, source_name):

        # Call superclass constructor
        super().__init__(source_name)

        # Save source name and feed url
        self.source_name = MediaSources['RSS'][source_name]['name']
        self.feed_url = MediaSources['RSS'][source_name]['rss_url']
        
        # Define logger
        self.logger = logging.getLogger("RSSMediaAgent-" + self.source_name)
    
    #
    # Start connection to RSS feeds and active listening forever
    #   ( This function is called in its own thread by AgentManager )
    #
    async def run(self):

        # Run while active is set
        while self.active:

            http_client = httpclient.AsyncHTTPClient()

            # Catch feed parsing exceptions
            try:

                # Fetch rss feed
                feed_request = httpclient.HTTPRequest(self.feed_url, validate_cert=False)
                response = await http_client.fetch(feed_request)

                # Make sure response is valid
                if not (response.code == 200 and response.body):
                    self.logger.error("Invalid response received from RSS feed")
                    raise InvalidRSSResponseException("Invalid response received from RSS feed")
                
                # Parse RSS feed
                feed = feedparser.parse(response.body)

                # Iterate through each entry in reverse
                for i in reversed(range(0, len(feed.entries))):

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
                    raw_title = feed.entries[i]['title']
                    raw_author = feed.entries[i]['author']
                    raw_summary = feed.entries[i]['summary']

                    # Remove <> tags with regex
                    clean_html = re.compile('<.*?>')
                    
                    # Clean html for raw fields
                    title = re.sub(clean_html, '', raw_title)
                    author = re.sub(clean_html, '', raw_author)
                    summary = re.sub(clean_html, '', raw_summary)
                    
                    # Encode to bytes, and decode to ascii ignoring un-convertible characters
                    title = title.encode().decode('ascii', 'ignore')
                    author = author.encode().decode('ascii', 'ignore')
                    summary = summary.encode().decode('ascii', 'ignore')
                    
                    # Define empty tags array 
                    tags = []

                    # Iterate through tag objects in feed entry
                    for tagObject in feed.entries[i]['tags']:
                        
                        # Save raw tag
                        raw_tag = tagObject['term']
                        
                        # Escape weird characters
                        tag = re.sub(clean_html, '', raw_tag)
                        tag = tag.encode().decode('ascii', 'ignore')
                        
                        # Save the term as the tag
                        tags.append(tag)

                    # Define the new entry object to store in database
                    new_entry = {
                        "title": title,
                        "author": author,
                        "summary": summary,
                        "tags": tags,
                        "url": feed.entries[i]['link'],
                        "published": time,
                        "source": self.source_name,
                    }

                    # Add newEntry via MediaAgent's addEntry (checks if new or old news)
                    if await self.add_media(new_entry):
                    
                        # Log successful entry addition
                        self.logger.info("Added new {} RSS entry".format(self.source_name))

            except tornado.httpclient.HTTPClientError as e:
                raise RSSHTTPException("Error with [{}]: {}".format(self.feed_url, str(e)))

            except httpclient.HTTPError as e:
                if "403" in str(e):
                    self.logger.error("Caught HTTP 403 exception: {}".format(str(e)))
                    self.logger.error("Sleeping for {} minutes...".format(self._REFRESH_RATE * 6))
                    await asyncio.sleep(self._REFRESH_RATE * 2)
                else:
                    self.logger.error("Caught HTTP exception: {}".format(str(e)))
                    self.logger.error("Sleeping for {} minutes...".format(self._REFRESH_RATE * 2))
                    await asyncio.sleep(self._REFRESH_RATE * 2)

            # Catch exception
            except Exception as e:
                raise e
              
            # Sleep for timeout value
            await asyncio.sleep(self._REFRESH_RATE)
            
            # Log search msg
            self.logger.info("{} - Searching...".format(self.source_name))
        
        
    
                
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

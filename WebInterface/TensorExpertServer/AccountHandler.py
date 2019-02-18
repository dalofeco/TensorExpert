from WebInterface.TensorExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
from Accounts.AccountManager import AccountManager
from utils.Logger import Logger
from utils import Safe
from Constants import CurrencyPairs

import json


#
class AccountHandler(AuthenticatedRequestHandler):

    # Constructor from AuthenticatedRequestHandler
    def constructor(self, kwargs):

        # Define logger instance
        self.LOGGER = Logger("AccountManager")

        # Make sure account manager is supplied
        if 'AccountManager' in kwargs:
            self.accountManager = kwargs['AccountManager']
        else:
            self.LOGGER.log("AccountManager not supplied")
            self.accountManager = AccountManager()


    # Handles an incoming Account related GET request and returns
    # the requested data in JSON format to the requestor
    # PARAMETERS:
    #   authToken: <string> - with token value
    #   clientID: <string> - with id under which token is stored
    # RETURNS to client:
    #   <JSON data>
    #
    async def get(self):

        # Log get request
        self.LOGGER.log("AccountHandler GET: {}".format(self.request.uri))

        # Attempt to authenticate user via cookie token
        username = await self.authenticateToken()

        # Make sure username is not None, and was successfully authenticated
        if username:

            # Balance requests
            if self.request.uri == "/wallet/details":

                # Get the account wallet info
                walletInfo = self.accountManager.getAccountWalletInfo(username)

                response = {
                    "profitUSD": walletInfo["profitUSD"],
                    "balances": walletInfo["balances"],
                    "value": walletInfo["value"],
                    "name": walletInfo["name"],
                    "txCount": walletInfo["txCount"]
                }

                # Send json dump of data
                self.write(json.dumps(response))
                return

            # Transactions request
            elif self.request.uri == "/transactions":

                # Create wallet and get transactions data
                accountTransactions = self.accountManager.getAccountTransactions(username)

                # Send json dump of data
                self.write(json.dumps(accountTransactions))
                return

            # Ticker request
            elif self.request.uri == "/ticker/tickers":

                # Define currency pairs to send
                currencyPairs = [
                    CurrencyPairs.BTC_USD,
                    CurrencyPairs.ETH_USD,
                    CurrencyPairs.LTC_USD,
                    CurrencyPairs.ETH_BTC,
                    CurrencyPairs.LTC_BTC,
                    CurrencyPairs.ADA_BTC
                ]

                # Get latest prices through user's wallet
                latestPrices = self.accountManager.getAccountLatestPrices(username)

                # Send JSON dump of latestPrices dict
                self.write(json.dumps(latestPrices))
                return

            # 404: Not found
            else:
                self.LOGGER.log("404: {}".format(self.request.uri))
                self.write("404")
                return

        # Unauthorized, redirect to login
        else:
            self.redirect("/login")
            return

    # Define expected keys
    NEW_TX_EXPECTED_KEYS = ["currency", "baseCurrency", "pairPrice",
                            "baseUSDPrice", "side", "amount", "fee", "exchange"]

    #
    # Handle authorized data submission requests
    #
    async def post(self):

        # Log POST request
        self.LOGGER.log("AccountHandler POST: {}".format(self.request.uri))

        # Authenticate user
        username = await self.authenticateToken()

        # If auth successful
        if username:

            # If a new tx request
            if self.request.uri == "/wallet/submitNewTransaction":

                # Parse body
                parsedBody = json.loads(self.request.body.decode("utf-8"))

                # If body is properly parse
                if parsedBody:

                    # Make sure expected values present
                    if Safe.keysInDict(parsedBody, self.NEW_TX_EXPECTED_KEYS):

                        # Create a new transaction for the user
                        self.accountManager.createNewTransaction(username, parsedBody)
                        self.sendSuccess(True)
                        return

                    else:
                        self.sendError("Insufficient data provided")
                else:
                    self.sendError("Invalid data format supplied")

            elif self.request.uri == "/wallet/csvTxUpload":
                print("Received CSV:")

                csvData = self.request.body.decode()
                self.accountManager.addCSVTransactions(username, csvData)
                self.sendSuccess(True)
                return

            else:
                print("Unrecognized request")
                print(self.request.uri)
                self.write("404")

        # Unauthenticated
        else:
            self.sendError("Unauthenticated")


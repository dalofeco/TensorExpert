/* WALLET.js by Dalofeco

    Adds wallet balance information to HTML content for the trader interface.

*/

// Currency pairs for transactions
var CURRENCY_PAIRS = {
    "BTC": [
        "ETH", "LTC", "MANA"
    ],
    "ETH": [
        "BLT"
    ],
    "USD": [
        "BTC", "ETH", "LTC"
    ]
}

var EXCHANGES = ["GDAX", "Binance"]

// -------------- DOCUMENT READY SCRIPT -----------------

$(document).ready(function() {
    
    // Register add tx and load csv button handlers
    $("#add-tx-button").click(NewTxModal.startModal)
    $("#load-csv-button").click(LoadCSVModal.startModal)
    
    // Start wallet to show relevant info
    Wallet.start()
    
})


// ************************************************** \\
// *************** MODAL DECLARATIONS *************** \\
// ************************************************** \\


// ---------------------------------------------- \\
//  --------------- NEW TX MODAL --------------- \\
// ---------------------------------------------- \\

var NewTxModal = {}

// Initialize defaults
NewTxModal.baseCurrency = "USD"
NewTxModal.currency = "BTC"
NewTxModal.exchange = "GDAX"
NewTxModal.pairPrice = 0
NewTxModal.baseUSDPrice = 0
NewTxModal.amount = 0
NewTxModal.fee = 0
NewTxModal.side = "Buy"


// Starts a new transaction modal, 
// prepares everything before displaying.
NewTxModal.startModal = function() {
    
    // Fills in the options inside currency selectors
    NewTxModal.populateSelectors(false)
    
    // Set handler for input change on all inputs
    $("#new-tx-form :input").change(NewTxModal.updateInput)
    
    // Register selector change listener for re-populating selectors
    $("#new-tx-base-currency-selector").change(NewTxModal.populateSelectors)
    
    // Activate the modal tx button click handler
    $("#submit-new-tx-button").click(NewTxModal.submitNewTransaction)
    
    // Register checkbox listeners
    $("#tx-buy-side-checkbox").change(NewTxModal.checkboxListener)
    $("#tx-sell-side-checkbox").change(NewTxModal.checkboxListener)
    
    // Mark default buy checkbox
    $("#tx-buy-side-checkbox").prop("selected", true)
    
    // Show the modal for creating a new transaction
    $("#new-transaction-modal").modal()
}


// Listener for input change events to update local entries
NewTxModal.updateInput = function(evt) {
    
    // Make sure event specified
    if (evt) {
        // And type is not checkbox
        if (evt.type != "checkbox") {
            // Get the name of field to update from event
            var inputName = evt.target.name

            // Get the value and set it to NewTxModal variable
            NewTxModal[inputName] = evt.target.value
        }
    }
}

// Populates currency and base currency 
// options in the new transaction modal 
NewTxModal.populateSelectors = function(evt) {

    var defaultPair = ""
    
    if (evt) {
        defaultPair = evt.target.value
    } else {
        
        // Get the default/currently set 
        defaultPair = NewTxModal.baseCurrency
        
        // Empty out base currencies
        $("#new-tx-base-currency-selector").empty()
    
        // Populate with all base currencies only first time (evt not specified) 
        for (var baseCurrency in CURRENCY_PAIRS) {    

            // Create option element, set text and attributes
            var opt = document.createElement("option")
            opt.setAttribute("value", baseCurrency)
            opt.setAttribute("id", baseCurrency + "-base-option")
            opt.innerHTML = baseCurrency

            // Add as child to selector
            $("#new-tx-base-currency-selector").append(opt)
        } 
        
    }
    
    // Empty out all children in selectors
    $("#new-tx-currency-selector").empty()
    $("#new-tx-exchange-selector").empty()    
    
    // Add pair currencies
    // Iterate through all again, this time, through the currencies available through the default base pair array
    for (var i = 0; i < CURRENCY_PAIRS[defaultPair].length; i++) {
        
        // Create option elements and set attributes
        var opt = document.createElement("option")
        opt.setAttribute("value", CURRENCY_PAIRS[defaultPair][i])
        opt.setAttribute("id", CURRENCY_PAIRS[defaultPair][i] + "-pair-option")
        opt.innerHTML = CURRENCY_PAIRS[defaultPair][i]
        
        // Add as a child in selector
        $("#new-tx-currency-selector").append(opt)
        
    }
    
    // Add all exchanges
    for (var i = 0; i < EXCHANGES.length; i++) {
        
        // Create option elements and set attributes
        var opt = document.createElement("option")
        opt.setAttribute("value", EXCHANGES[i])
        opt.setAttribute("id", EXCHANGES[i] + "-exchange-option")
        opt.innerHTML = EXCHANGES[i]
        
        // Add as a child in selector
        $("#new-tx-exchange-selector").append(opt) 
    }
}

NewTxModal.checkboxListener = function() {
        
    // Only allow one selection
    if (this.value == "Buy") {
        $("#tx-sell-side-checkbox").prop('checked', false)
        NewTxModal.side = "Buy"
    } else {
        $("#tx-buy-side-checkbox").prop('checked', false)
        NewTxModal.side = "Sell"
    }
}

NewTxModal.submitNewTransaction = function() { 
    
    // Define data as JSON friendly format
    var data = {
        "baseCurrency": NewTxModal.baseCurrency,
        "currency": NewTxModal.currency,
        "exchange": NewTxModal.exchange,
        "pairPrice": NewTxModal.pairPrice,
        "baseUSDPrice": NewTxModal.baseUSDPrice,
        "amount": NewTxModal.amount,
        "fee": NewTxModal.fee,
        "side": NewTxModal.side
    }
    
    console.log("TX DATA to SEND")
    console.log(data)
    
    // Create a POST request to server to submit new tx data
    $.ajax({
        type: "POST",
        url: '/wallet/submitNewTransaction',
        contentType: "application/json",
        data: JSON.stringify(data),
        dataType: "json",
        success: function(responseText) {
            // Parse response and make sure proper
            var responseJSON = JSON.parse(responseText);
            if (responseJSON) {

                // React based on reply
                if (responseJSON['success']) {
                    window.alert("Successfully added new transaction!");
                } else if (responseJSON['error']) {
                    window.alert("Error:" + responseJSON['error']);
                } else {
                    window.alert("Some weird unknown error occured.");
                }

            }
        }
    });
}


// ---------------------------------------------- \\
// --------------- LOAD CSV MODAL --------------- \\
// ---------------------------------------------- \\
var LoadCSVModal = {}

// Prepares and displayes the modal to load transactions
// from a csv file. Serves as a button listener.
//
LoadCSVModal.startModal = function() {
    
    // Activate the modal upload button
    $("#upload-csv-button").click(LoadCSVModal.uploadCSVFile)
    
    // Show the modal for uploading csv 
    $("#csv-upload-modal").modal()
}

LoadCSVModal.submitNewTransaction = function() {
    
    
    
}

// Upload CSV file, mapped to submit upload button
LoadCSVModal.uploadCSVFile = function() {
    
    // Get file from picker
    var file = $("#tx-csv-file-picker")[0].files[0]

    // Make sure file is specified
    if (file) {
        
        // Create reader to read file as text
        var reader = new FileReader()
        reader.readAsText(file, 'UTF-8')
        
        // Define on load function for reader
        reader.onload = function(event) {
            
            // Get data and filename to upload
            var data = event.target.result
            var filename = $("#tx-csv-file-picker")[0].files[0].name
            
            $.post('/csv-tx-upload', {
                data: result,
                name: filename
            }, function() {
                console.log("Successful upload!")
            });
            
        }
        
    }
    
}


// Listener for file picker change
LoadCSVModal.onFilePickerChange = function() {
    var file = $("#tx-csv-file-picker")[0].files[0]

    $("#tx-file-name-label").text(file.name)
    $("#tx-file-size-label").text(file.size + "KB")
}



// ************************************** \\
// *************** WALLET *************** \\
// *************************************** \\

var Wallet = {}
Wallet.balances = {}
Wallet.tickerData = {}

// Function to start a Wallet's normal operation
Wallet.start = function() {
    Wallet.getBalances(Wallet.displayBalances)
    Wallet.getTickers(Wallet.displayTickersTable)
}

// Sort data by specified key
Wallet.sortTickerData = function(data, key) {
    
    for (var i = 0; i < data.length; i++) {
        for (var ii = 0; i < data[i].length; i++) {
            currencyPair = data[i][ii]
        }
    }
}

// Fetches the balances from server and updates them 
// in the object's variable
Wallet.getBalances = function(callback) {
    
    // Send GET request to get wallet balance data
    $.get('/balances', function(responseText) {
        
        // Parse JSON response
        response = JSON.parse(responseText)
        
        // Make sure response is not null
        if (response) {

            // Make sure all expected fields are present
            if (response.hasOwnProperty("balances" && response.hasOwnProperty("profitUSD"))) {
                if (response.hasOwnProperty("value") && response.hasOwnProperty("name") && response.hasOwnProperty("txCount")) {
                    
                    // Get wallet balances 
                    Wallet.balances = response['balances']
                    
                    // Get extra values
                    Wallet.profitUSD = response['profitUSD']
                    Wallet.value = response['value']
                    Wallet.walletName = response['name']
                    Wallet.txCount = response['txCount']
                    
                    callback()

                } else {
                    console.log("Unexpected data")
                    console.log(response)
                }
            } else {
                console.log("unexpected data")
                console.log(response)
            }
        }
    });
    
}

// Displays the balances in table form after loading
Wallet.displayBalances = function() {
    
    // Generate balances table and replace the placeholder on HTML
    balancesTable = Wallet.generateBalancesTable(Wallet.balances)
    $("#wallet-balance-table").replaceWith(balancesTable)

    // And display them (rounded) on appropriate label
    $("#usd-profit").text("USD Profit: " + (Wallet.profitUSD).toFixed(2).toString())
    $("#usd-value").text("USD Value: " + (Wallet.value).toFixed(2).toString())
    $("#wallet-name").text(Wallet.walletName.toString())
    $("#tx-count").text("TX Count: " + Wallet.txCount.toString()) 
}

// Fetches the tickers from server and updates them in Wallet
Wallet.getTickers = function() {
    
    // Send GET request to get tickers data
    $.get('/tickers', function(responseText) {
        
        // Get balances
        Wallet.tickerData = JSON.parse(responseText)
    })
}

Wallet.displayTickersTable = function() {
    // Generate tickers table from response data
    tickersTable = Wallet.generateTickersTable(Wallet.tickerData)

    // Add to DOM tree
    $("#wallet-ticker-table").replaceWith(tickersTable)
}

// Generates an HTML table with balances and returns it
Wallet.generateBalancesTable = function(balances) {
    
    // Create table elements
    var table = document.createElement("table")
    var tableBody = document.createElement("tbody")
    
    // Create the header row, cell, and text elements
    var headerRow = document.createElement("tr")
    
    var currencyHeaderCell = document.createElement("th")
    var balanceHeaderCell = document.createElement("th")
    
    var currencyText = document.createTextNode("Currency")
    var balanceText = document.createTextNode("Balance")
    
    // Put em together
    currencyHeaderCell.appendChild(currencyText)
    balanceHeaderCell.appendChild(balanceText)
    
    // Set class for CSS customizations
    currencyHeaderCell.setAttribute("class", "wallet-balances-header-cell")
    balanceHeaderCell.setAttribute("class", "wallet-balances-header-cell")
    
    // Add to row
    headerRow.append(currencyHeaderCell)
    headerRow.append(balanceHeaderCell)
    
    // Append header row to table body
    tableBody.appendChild(headerRow)
    
    // For each element make a new row, and add to the table body
    for (var key in balances) {
        
        // Create elements
        var row = document.createElement("tr")
        var currencyCell = document.createElement("td")
        var balanceCell = document.createElement("td")
        
        var currencyText = document.createTextNode(key)
        var balanceText = document.createTextNode((balances[key]).toFixed(4))
        
        // Append text to cells
        currencyCell.appendChild(currencyText)
        balanceCell.appendChild(balanceText)
        
        // Set class for CSS customization
        currencyCell.setAttribute("class", "wallet-balances-cell")
        balanceCell.setAttribute("class", "wallet-balances-cell")
        
        row.appendChild(balanceCell)
        row.appendChild(currencyCell)
        
        tableBody.appendChild(row)
        
    }
    
    // Add body to table
    table.appendChild(tableBody)
    
    // ID and Class for CSS customizations
    table.setAttribute("id", "wallet-balances-table")
    table.setAttribute("class", "table table-hover")

    
    return table    
}

// Generates HTML table for tickers and returns it
Wallet.generateTickersTable = function(tickers) {
    
    // Get table element
    var table = document.getElementById("wallet-ticker-table")
    
    // Create table body
    var tableBody = document.createElement("tbody")
    
    // Create header row and elements
    var headerRow = document.createElement("tr")
    
    var priceHText = document.createTextNode("Base Price")
    var exchangeHText = document.createTextNode("Exchange")
    var currencyPairHText = document.createTextNode("Currency Pair")
    
    var priceHCell = document.createElement("th")
    var exchangeHCell = document.createElement("th")
    var currencyPairHCell = document.createElement("th")
    
    priceHCell.appendChild(priceHText)
    exchangeHCell.appendChild(exchangeHText)
    currencyPairHCell.appendChild(currencyPairHText)
    
    // Sortable attributes
    priceHCell.setAttribute("data-field", "Price")
    priceHCell.setAttribute("data-sortable", true)
    exchangeHCell.setAttribute("data-field", "Exchange")
    exchangeHCell.setAttribute("data-sortable", true)
    currencyPairHCell.setAttribute("data-field", "Currency")
    currencyPairHCell.setAttribute("data-sortable", true)

    priceHCell.setAttribute('class', 'wallet-ticker-header-cell')
    exchangeHCell.setAttribute('class', 'wallet-ticker-header-cell')
    currencyPairHCell.setAttribute('class', 'wallet-ticker-header-cell')
    
    headerRow.appendChild(currencyPairHCell)
    headerRow.appendChild(priceHCell)
    headerRow.appendChild(exchangeHCell)
    
    tableBody.appendChild(headerRow)
    
    
    // For each currency pair, add a new row with its data
    for (var currencyPair in tickers) {

        row = document.createElement("tr")

        priceTextNode = document.createTextNode(tickers[currencyPair]['price'])
        exchangeTextNode = document.createTextNode(tickers[currencyPair]['exchange'])
        currencyPairTextNode = document.createTextNode(currencyPair)

        priceCell = document.createElement("td")
        exchangeCell = document.createElement("td")
        currencyPairCell = document.createElement("td")

        priceCell.setAttribute("class", "wallet-ticker-cell")
        exchangeCell.setAttribute("class", "wallet-ticker-cell")
        currencyPairCell.setAttribute("class", "wallet-ticker-cell")

        priceCell.appendChild(priceTextNode)
        exchangeCell.appendChild(exchangeTextNode)
        currencyPairCell.appendChild(currencyPairTextNode)

        row.appendChild(currencyPairCell)
        row.appendChild(priceCell)
        row.appendChild(exchangeCell)

        tableBody.appendChild(row)
    }
    
    // Add body to table
    table.appendChild(tableBody)
    
    // Set additional attributes to table 
    table.setAttribute("id", "wallet-ticker-table")
    table.setAttribute("class", "table table-hover")
    
    return table
}
$(document).ready(function() {
    
    Ticker.getTickers()
    
})


Ticker = {}

// Fetches the tickers from server and updates them in Wallet
Ticker.getTickers = function() {
    
    // Send GET request to get tickers data
    $.get('/ticker/tickers', function(responseText) {
        
        // Get balances
        tickerData = JSON.parse(responseText)
        Ticker.displayTickersTable(tickerData)
    })
}


// Displays the tickers table with fetched data provided
Ticker.displayTickersTable = function(tickerData) {
    
    // Generate tickers table from response data
    tickersTable = Ticker.generateTickersTable(tickerData)

    // Add to DOM tree
    $("#wallet-ticker-table").replaceWith(tickersTable)
}

// Sort data by specified key
Ticker.sortTickerData = function(data, key) {
    
    for (var i = 0; i < data.length; i++) {
        for (var ii = 0; i < data[i].length; i++) {
            currencyPair = data[i][ii]
        }
    }
}


// Generates HTML table for tickers and returns it
Ticker.generateTickersTable = function(tickers) {
    
    // Get table element
    var table = document.getElementById("wallet-ticker-table")
    
    // Create table body
    var tableBody = document.createElement("tbody")
    
    // Create header row and elements
    var headerRow = document.createElement("tr")
    
    var priceHText = document.createTextNode("Base Price")
    var exchangeHText = document.createTextNode("Exchange")
    var currencyPairHText = document.createTextNode("Currency Pair")
    var lastUpdatedHText = document.createTextNode("Last Updated")
    
    var priceHCell = document.createElement("th")
    var exchangeHCell = document.createElement("th")
    var currencyPairHCell = document.createElement("th")
    var lastUpdatedHCell = document.createElement("th")
    
    priceHCell.appendChild(priceHText)
    exchangeHCell.appendChild(exchangeHText)
    currencyPairHCell.appendChild(currencyPairHText)
    lastUpdatedHCell.appendChild(lastUpdatedHText)
    
    // Sortable attributes
    priceHCell.setAttribute("data-field", "Price")
    priceHCell.setAttribute("data-sortable", true)
    exchangeHCell.setAttribute("data-field", "Exchange")
    exchangeHCell.setAttribute("data-sortable", true)
    currencyPairHCell.setAttribute("data-field", "Currency")
    currencyPairHCell.setAttribute("data-sortable", true)
    lastUpdatedHCell.setAttribute("data-field", "Last Updated")
    lastUpdatedHCell.setAttribute("data-sortable", false)

    priceHCell.setAttribute('class', 'wallet-ticker-header-cell')
    exchangeHCell.setAttribute('class', 'wallet-ticker-header-cell')
    currencyPairHCell.setAttribute('class', 'wallet-ticker-header-cell')
    lastUpdatedHCell.setAttribute('class', 'wallet-ticker-header-cell')
    
    headerRow.appendChild(currencyPairHCell)
    headerRow.appendChild(priceHCell)
    headerRow.appendChild(exchangeHCell)
    headerRow.appendChild(lastUpdatedHCell)
    
    tableBody.appendChild(headerRow)
    
    
    // For each currency pair, add a new row with its data
    for (var currencyPair in tickers) {

        row = document.createElement("tr")

        priceTextNode = document.createTextNode(tickers[currencyPair]['price'])
        exchangeTextNode = document.createTextNode(tickers[currencyPair]['exchange'])
        currencyPairTextNode = document.createTextNode(currencyPair)
        lastUpdatedTextNode = document.createTextNode(tickers[currencyPair]['lastUpdated'])

        priceCell = document.createElement("td")
        exchangeCell = document.createElement("td")
        currencyPairCell = document.createElement("td")
        lastUpdatedCell = document.createElement("td")

        priceCell.setAttribute("class", "wallet-ticker-cell")
        exchangeCell.setAttribute("class", "wallet-ticker-cell")
        currencyPairCell.setAttribute("class", "wallet-ticker-cell")
        lastUpdatedCell.setAttribute("class", "wallet-ticker-cell")
        
        priceCell.appendChild(priceTextNode)
        exchangeCell.appendChild(exchangeTextNode)
        currencyPairCell.appendChild(currencyPairTextNode)
        lastUpdatedCell.appendChild(lastUpdatedTextNode)

        row.appendChild(currencyPairCell)
        row.appendChild(priceCell)
        row.appendChild(exchangeCell)
        row.appendChild(lastUpdatedCell)

        tableBody.appendChild(row)
    }
    
    // Add body to table
    table.appendChild(tableBody)
    
    // Set additional attributes to table 
    table.setAttribute("id", "wallet-ticker-table")
    table.setAttribute("class", "table table-hover")
    
    return table
}
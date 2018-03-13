/* WALLET.js by Dalofeco

    Adds wallet balance information to HTML content for the trader interface.

*/

var TICKER_DATA = {}

// -------------- DOCUMENT READY SCRIPT -----------------

$(document).ready(function() {
    getBalances()
    getTickers()
})

// Sort data by specified key
function sortTickerData(data, key) {
    
    for (var i = 0; i < data.length; i++) {
        for (var ii = 0; i < data[i].length; i++) {
            
            currencyPair = data[i][ii]
            
        }
    }
    
}

// Fetches the balances from server and updates them in page
function getBalances() {
    
    // Send GET request to get wallet balance data
    $.get('/balances', function(responseText) {
        
        // Parse JSON response
        response = JSON.parse(responseText)
        
        // Generate balances table and replace the placeholder on HTML
        balancesTable = generateBalancesTable(response['balances'])
        $("#wallet-balance-table").replaceWith(balancesTable)
        
        // Get extra values
        profitUSD = response['profitUSD']
        value = response['value']
        walletName = response['name']
        txCount = response['txCount']
        
        // And display them (rounded) on appropriate label
        $("#usd-profit").text("USD Profit: " + (profitUSD).toFixed(2).toString())
        $("#usd-value").text("USD Value: " + (value).toFixed(2).toString())
        $("#wallet-name").text(walletName.toString())
        $("#tx-count").text("TX Count: " + txCount.toString())        
    });
    
}

// Fetches the tickers from server and updates them in page
function getTickers() {
    
    // Send GET request to get tickers data
    $.get('/tickers', function(responseText) {
        
        // Get balances
        TICKER_DATA = JSON.parse(responseText)
        
        // Generate tickers table from response data
        tickersTable = generateTickersTable(TICKER_DATA)
        
        // Add to DOM tree
        $("#wallet-ticker-table").replaceWith(tickersTable)
    })
}

// Generates an HTML table with balances and returns it
function generateBalancesTable(balances) {
    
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
function generateTickersTable(tickers) {
    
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

    priceHCell.setAttribute('class', 'ticker-header-cell')
    exchangeHCell.setAttribute('class', 'ticker-header-cell')
    currencyPairHCell.setAttribute('class', 'ticker-header-cell')
    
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
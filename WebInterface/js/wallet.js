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
    
    $.get('/balances', function(responseText) {
        
        response = JSON.parse(responseText)
        
        balancesTable = generateBalancesTable(response['balances'])
        $("#wallet-balance-div").append(balancesTable)
        
        profitUSD = response['profitUSD']
        value = response['value']
        walletName = response['name']
        txCount = response['txCount']
        
        $("#usd-profit").text("USD Profit: " + (profitUSD).toFixed(2).toString())
        $("#usd-value").text("USD Value: " + (value).toFixed(2).toString())
        $("#wallet-name").text(walletName.toString())
        $("#tx-count").text("TX Count: " + txCount.toString())        
    });
    
}

function getTickers() {
    
    $.get('/tickers', function(responseText) {
        
        // Get balances
        TICKER_DATA = JSON.parse(responseText)
        
        // Generate tickers table from response data
        tickersTable = generateTickersTable(TICKER_DATA)
        
        // Add to DOM tree
        $("#wallet-ticker-div").append(tickersTable)
    })
}

// Generates an HTML table with balances and returns it
function generateBalancesTable(balances) {
    
    // Create table elements
    var table = document.createElement("table")
    var tableBody = document.createElement("tbody")
    
    for (var key in balances) {
        var row = document.createElement("tr")
        var currencyCell = document.createElement("td")
        var balanceCell = document.createElement("td")
        
        var currencyText = document.createTextNode(key)
        var balanceText = document.createTextNode((balances[key]).toFixed(4))
        
        currencyCell.appendChild(currencyText)
        balanceCell.appendChild(balanceText)
        
        currencyCell.setAttribute("class", "wallet-balances-cell")
        balanceCell.setAttribute("class", "wallet-balances-cell")
        
        row.appendChild(balanceCell)
        row.appendChild(currencyCell)
        
        tableBody.appendChild(row)
        
    }
    
    table.appendChild(tableBody)
    table.setAttribute("id", "balances-table")
    table.setAttribute("class", "wallet-ticker-table table tabled-striped")

    
    return table    
}

function generateTickersTable(tickers) {
    
    // Get table element
    var table = document.getElementById("wallet-ticker-table")
    
    // Create table body
    var tableBody = document.createElement("tbody")
    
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
    
    for (var exchange in tickers) {
        for (var currencyPair in tickers[exchange]) {
            
            row = document.createElement("tr")
            
            priceTextNode = document.createTextNode(tickers[exchange][currencyPair]['price'])
            exchangeTextNode = document.createTextNode(exchange)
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
    }
    
    
    table.appendChild(tableBody)
    
    return table
}
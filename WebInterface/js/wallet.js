/* WALLET.js by Dalofeco

    Adds wallet balance information to HTML content for the trader interface.

*/


// -------------- DOCUMENT READY SCRIPT -----------------

$(document).ready(function() {
    getBalances()
})


// Fetches the balances from server and updates them in page
function getBalances() {
    
    $.get('/balances', function(responseText) {
        
        console.log(responseText)
        
        response = JSON.parse(responseText)
        
        table = generateBalancesTable(response['balances'])
        $("#wallet-balance-div").append(table)
        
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

// Generates an HTML table with balances and returns it
function generateBalancesTable(balances) {
    
    // Create table elements
    var table = document.createElement("table")
    var tableBody = document.createElement("tbody")
    
    for (var key in response['balances']) {
        var row = document.createElement("tr")
        var currencyCell = document.createElement("td")
        var balanceCell = document.createElement("td")
        
        var currencyText = document.createTextNode(key)
        var balanceText = document.createTextNode((balances[key]).toFixed(4))
        
        currencyCell.appendChild(currencyText)
        balanceCell.appendChild(balanceText)
        
        currencyCell.setAttribute("align", "left")
        balanceCell.setAttribute("align", "right")
        
        row.appendChild(balanceCell)
        row.appendChild(currencyCell)
        
        tableBody.appendChild(row)
        
    }
    
    table.appendChild(tableBody)
    table.setAttribute("align", "center")
    table.setAttribute("border", "2")
    table.setAttribute("id", "balances-table")
    
    console.log(table)
    
    return table    
}
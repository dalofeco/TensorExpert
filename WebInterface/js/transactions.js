/* TRANSACTIONS.js by Dalofeco

    Adds wallet balance information to HTML content for the trader interface.

*/


// -------------- DOCUMENT READY SCRIPT -----------------

$(document).ready(function() {
    
    //$("#add-tx-button").on("click", addTransaction)
    
    getTransactions()
})


// Fetches the transactions from server and updates them in page
function getTransactions() {
    
    $.get('/transactions', function(responseText) {
        
        response = JSON.parse(responseText)
        
        table = generateTransactionsTable(response)
        $("#transactions-table-div").append(table)
             
    });
    
}

// Generates an HTML table with transactions and returns it
function generateTransactionsTable(transactions) {
    
    var headers = ["Time", "Pair Currency", "Base Currency", "Side", "Amount", "Pair Price", "Base Cost", "Pair Price (USD)", "Base Price (USD)", "Fee (USD)", "Total USD Cost", "Exchange"];
    
    // Create table elements
    var table = document.createElement("table")
    var tableBody = document.createElement("tbody")
    
    // Create and add first row of headers
    var headerRow = document.createElement("tr")
    
    var deleteCell = document.createElement("th");
    headerRow.appendChild(deleteCell);
    
    // Iterate through each key
    for (var i = 0; i < headers.length; i++) {
        var cellText = document.createTextNode(headers[i])
        var cell = document.createElement("th")
        
        cell.appendChild(cellText)
        cell.setAttribute("class", "transaction-header-cell")
        
        headerRow.appendChild(cell)
    }
    
    // Add headers row
    tableBody.appendChild(headerRow)
    
    
    // Create a row for each transaction
    for (var i = 0; i < transactions.length; i++) {
        var row = document.createElement("tr")
        
        var deleteIcon = document.createElement("i")
        deleteIcon.setAttribute("class", "fas fa-trash-alt")
        
        var deleteButton = document.createElement("button");
        deleteButton.setAttribute("class", "btn btn-default btn-sm delete-tx-button")
        deleteButton.appendChild(deleteIcon)
        
        var deleteCell = document.createElement("td");
        deleteCell.appendChild(deleteButton);
        row.appendChild(deleteCell);
        
        var timeTextNode = document.createTextNode(transactions[i]['time'])
        var pairCurrencyNode = document.createTextNode(transactions[i]['currency'])
        var baseCurrencyNode = document.createTextNode(transactions[i]['baseCurrency'])
        var sideNode = document.createTextNode(transactions[i]['side'])
        var amountNode = document.createTextNode(transactions[i]['amount'])
        var pairPriceNode = document.createTextNode(transactions[i]['pairPrice'])
        var baseCostTextNode = document.createTextNode(transactions[i]['baseCost'])
        var pairUSDPriceNode = document.createTextNode(transactions[i]['pairUSDPrice'])
        var baseUSDPriceNode = document.createTextNode(transactions[i]['baseUSDPrice'])
        var feeNode = document.createTextNode(transactions[i]['fee'])
        var usdCostNode = document.createTextNode(transactions[i]['usdCost'])
        var exchangeNode = document.createTextNode(transactions[i]['exchange'])
        
        var timeCell = document.createElement("td")
        var pairCurrencyCell = document.createElement("td")
        var baseCurrencyCell = document.createElement("td")
        var sideCell = document.createElement("td")
        var amountCell = document.createElement("td")
        var pairPriceCell = document.createElement("td")
        var baseCostCell = document.createElement("td")
        var pairUSDPriceCell = document.createElement("td")
        var baseUSDPriceCell = document.createElement("td")
        var feeCell = document.createElement("td")
        var usdCostCell = document.createElement("td")
        var exchangeCell = document.createElement("td")
        
        timeCell.setAttribute("class", "transaction-table-cell")
        pairCurrencyCell.setAttribute("class", "transaction-table-cell")
        baseCurrencyCell.setAttribute("class", "transaction-table-cell")
        sideCell.setAttribute("class", "transaction-table-cell")
        amountCell.setAttribute("class", "transaction-table-cell")
        pairPriceCell.setAttribute("class", "transaction-table-cell")
        baseCostCell.setAttribute("class", "transaction-table-cell")
        pairUSDPriceCell.setAttribute("class", "transaction-table-cell")
        baseUSDPriceCell.setAttribute("class", "transaction-table-cell")
        feeCell.setAttribute("class", "transaction-table-cell")
        usdCostCell.setAttribute("class", "transaction-table-cell")
        exchangeCell.setAttribute("class", "transaction-table-cell")
        
        timeCell.appendChild(timeTextNode)
        pairCurrencyCell.appendChild(pairCurrencyNode)
        baseCurrencyCell.appendChild(baseCurrencyNode)
        sideCell.appendChild(sideNode)
        amountCell.appendChild(amountNode)
        pairPriceCell.appendChild(pairPriceNode)
        baseCostCell.appendChild(baseCostTextNode)
        pairUSDPriceCell.appendChild(pairUSDPriceNode)
        baseUSDPriceCell.appendChild(baseUSDPriceNode)
        feeCell.appendChild(feeNode)
        usdCostCell.appendChild(usdCostNode)
        exchangeCell.appendChild(exchangeNode)
                
        
        row.appendChild(timeCell)
        row.appendChild(pairCurrencyCell)
        row.appendChild(baseCurrencyCell)
        row.appendChild(sideCell)
        row.appendChild(amountCell)
        row.appendChild(pairPriceCell)
        row.appendChild(baseCostCell)
        row.appendChild(pairUSDPriceCell)
        row.appendChild(baseUSDPriceCell)
        row.appendChild(feeCell)
        row.appendChild(usdCostCell)
        row.appendChild(exchangeCell)
        
        // Add row to table body
        tableBody.appendChild(row)
    }
    
    // Add body to table, attributes, and return
    table.appendChild(tableBody)
    table.setAttribute("align", "center")
    table.setAttribute("border", "2")
    table.setAttribute("id", "transactions-table")
    
    return table    
}

function addTransaction(event) {
    console.log(event)
}
/* 
    Yeah, document this properly... #TODO
*/


AVAILABLE_CURRENCIES = ["BTC-USD", "LTC-USD", "ETH-USD"]


$(document).ready(function() {
    
    // Define handler for currency picker modal
    $("#currency-picker-button").click(CurrencyPickerModal.startModal)
    
    // Fetch crypto prices
    CryptoChart.fetchCryptoPrices("GDAX", "BTC-USD")
    
})

var CryptoChart = {}

CryptoChart.fetchCryptoPrices = function(exchange, currencyPair) {
    
    CryptoChart.exchange = exchange;
    CryptoChart.currencyPair = currencyPair;
    
    $.ajax({
        type: "GET",
        url: "/data/prices?exchange=" + exchange + "&currencyPair= " + currencyPair,
        dataType: "json",
        success: CryptoChart.generateChart
    })
    
}


// Handler for fetch crypto prices success 
CryptoChart.generateChart = function(chartData) {
    
    // Init x and y data
    var prices = []
    var timeStrings = []
    
    var MAX_ELEMENTS = 400;
    
    var INTERVAL = Math.floor(chartData.length / MAX_ELEMENTS)
    
    // Loop through the chart data and populate X and Y datasets
    for (var i = 0; i < chartData.length; i++) {
        
        if (i % INTERVAL == 0) {
            
            // Add price to prices
            prices.push(chartData[i]['price'])
            
            // Create new date specifying time in ms
            var date = new Date(chartData[i]['time'] * 1000)
            timeStrings.push(date.toString())
        }
    }
    
    // Create a canvas element and set its attributes
    var canvas = document.createElement("canvas")
    canvas.setAttribute("id", "currency-chart-canvas")
    canvas.setAttribute("width", "94%")
    
    // Get the canvas context
    var ctx = canvas.getContext("2d")
    
    // Create a new chart and define its data
    var cryptoChart = new Chart(ctx, {
        
        type: "line",
        data: {
            labels: timeStrings,
            datasets: [{
                label: CryptoChart.currencyPair,
                data: prices,
                pointRadius: 1,
                borderWidth: 2
            }],
        },
        options: {
            scales: {
                xAxes: [{
                    time: {
                        displayFormats: {
                            hour: 'MMM D h:mm a'
                        }
                    },
                    type: 'time',
                    distribution: 'linear',
                    data: {
                        source: 'labels',
                    }
                    
                }],
                yAxes: [{
                    scaleLabel: {
                        display: true,
                        labelString: 'Price in $USD'
                    }
                }]
            },
            //responsive: true
        }           
    })
    
    // Delete previous and add canvas to page
    $("#chart-div").empty()
    $("#chart-div").append(canvas)
    
    // Update the exchange label and currency pair active page label
    $("#exchange-label").text(CryptoChart.exchange)
    $("#active-page").empty()
    $("#active-page").append(document.createTextNode(CryptoChart.currencyPair))
    
};



var CurrencyPickerModal = {}

CurrencyPickerModal.startModal = function() {
    
    // Make sure body is empty
    $("#currency-picker-body").empty()
    
    var row = document.createElement("div")
    row.setAttribute("class", "row")
    
    // For each currency
    for (var i = 0; i < AVAILABLE_CURRENCIES.length; i++) {  
        
        var col = document.createElement("div")
        col.setAttribute("class", "col col-sm-6")
        
        var btn = document.createElement("button")
        btn.setAttribute("class", "btn btn-xs")
        btn.setAttribute("data-dismiss", "modal")
        btn.innerHTML = AVAILABLE_CURRENCIES[i]
        btn.value = AVAILABLE_CURRENCIES[i]
        btn.onclick = function() {
            
            // Call fetch crypto prices to refresh the graph
            CryptoChart.fetchCryptoPrices("GDAX", this.value)
            
        }
        
        // Append btn to col, col to row
        col.appendChild(btn)
        row.appendChild(col)
    }
    
    // Append row to body
    $("#currency-picker-body").append(row)
    
    // Arise modal
    $("#currency-picker-modal").modal()
    
    
    
}
/* 
 
    cryptoChart.js
    
    Declares a CryptoChart class with functions for fetching data
        and outputting into a graph chart.
    
    Also contains a CurrencyPickerModal declaration, and other objects for UI
 
*/

// Define the avaliable currencies for the picker modal
AVAILABLE_CURRENCIES = ["BTC-USD", "LTC-USD", "ETH-USD"]


$(document).ready(function() {
    
    // Define handler for currency picker modal
    $("#currency-picker-button").click(CurrencyPickerModal.startModal)
    
    // Fetch crypto prices
    CryptoChart.fetchCryptoPrices("GDAX", "BTC-USD")
    
})

// Define the CryptoChart object and its functions
var CryptoChart = {}

// Function for fetching prices for specific exchange and pairs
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
    
    console.log(chartData)
    
    // Init time(x) and prices(y) data
    var prices = []
    var timeStrings = []
    
    // Init media events data
    var media = []
    
    // Define max num of elements to draw
    var MAX_ELEMENTS = 400;
    
    // Define an interval for fetching prices (ensure defined MAX_ELEMENTS)
    var PRICE_INTERVAL = Math.floor(chartData['prices'].length / MAX_ELEMENTS)
    PRICE_INTERVAL = 1;
    
    // Loop through the chart price data and populate X and Y datasets
    for (var i = 0; i < chartData['prices'].length; i++) {
        
        if (i % PRICE_INTERVAL == 0) {
            
            // Create new entry object
            entry = {
                'x': chartData['prices'][i]['time'] * 1000,
                'y': chartData['prices'][i]['price'],
            }
            
            // Add x,y entry to prices
            prices.push(entry)
//            
//            // Create new date specifying time in ms
//            var date = new Date(chartData['prices'][i]['time'] * 1000)
//            timeStrings.push(date.toString())
        }
    }
    
    // Loop through chart media data and populate second X and Y dataset
    for (var i = 0; i < chartData['media'].length; i++) {
        
        // Add time and binary 1 for event
        entry = { 'x': chartData['media'][i]['published'] * 1000,
                  'y': 1,
                  'source': chartData['media'][i]['source'],
                  'tag': chartData['media'][i]['tags'][0],
                  'url': chartData['media'][i]['url'] 
                }
        
        // Add entry
        media.push(entry)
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
            datasets: [{
                label: CryptoChart.currencyPair,
                xAxisID: 'TimeAxis',
                yAxisID: 'Price',
                data: prices,
                pointRadius: 1,
                borderWidth: 1
            },{
                label: "Media Events",
                xAxisID: 'TimeAxis',
                yAxisID: 'Media',
                data: media,
                pointRadius: 2,
                backgroundColor: "Blue",
                showLine: false,
            }]
        },
        options: {
            scales: {
                xAxes: [{
                    id: 'TimeAxis',
                    time: {
                        displayFormats: {
                            hour: 'MMM D h:mm a',
                            timezone: "UTC"
                        }
                    },
                    type: 'time',
                    distribution: 'linear',
                    data: {
                        source: prices,
                    }
                    
                }],
                yAxes: [
                    {
                        'id': 'Price',
                        position: 'left',
                        scaleLabel: {
                            display: true,
                            labelString: 'Price in $USD'
                        }
                    },{
                        id: 'Media',
                        position: 'right',
                        ticks: { max: 2,
                                 min: 0 },
                        scaleLabel: {
                            display: true,
                            labelString: 'Media Events',
                            
                        }
                    }
                ]
            },
            tooltips: {
                callbacks: {
                    
                    // Defines tooltip title item
                    title: function(tooltipItem, data) {
                        
                        // Init empty title 
                        var title = "";
                        
                        // Get dataset and data point index
                        datasetIndex = tooltipItem[0]['datasetIndex']
                        dataIndex = tooltipItem[0]['index']
                        
                        // If price, title is exchange
                        if (datasetIndex == 0) { 
                            title = CryptoChart.exchange   
                        
                        // Else if media event, title is source
                        } else {
                            data = data['datasets'][datasetIndex]['data'][dataIndex]
                            title = data['source']
                        }
                        
                        return title;
                    },
                    
                    // Defines after title date for price
                    afterTitle: function(tooltipItem, data) {
                        
                        // Init empty text
                        var text = ""
                        
                        // Get dataset and data point index
                        datasetIndex = tooltipItem[0]['datasetIndex']
                        dataIndex = tooltipItem[0]['index']
                        
                        // If price, after title is date
                        if (datasetIndex == 0) { 
                            
                            // Get specific data entry
                            data = data['datasets'][datasetIndex]['data'][dataIndex]
                            
                            // Get time from data and convert to date string
                            var date = new Date(data['x'])
                            var options = {
                                hour: 'numeric',
                                minute: 'numeric',
                                second: 'numeric'
                            }
            
                            // Set text to locate date string
                            text = date.toLocaleDateString("en-US", options)
                            
                        // Else if media event, text is null
                        } else {
                            text = null
                        }
                        
                        return text;
                    },
                    
                    // Defines tooltip label item
                    label: function(tooltipItem, data) {
                        
                        // Init empty label 
                        var label = "";
                        
                        // Get dataset and data point index
                        datasetIndex = tooltipItem['datasetIndex']
                        dataIndex = tooltipItem['index']
                        
                        // If price, label is currency pair
                        if (datasetIndex == 0) { 
                            label = CryptoChart.currencyPair   
                        
                        // Else if media event, label is tag
                        } else {
                
                            // Get specific data entry
                            var data = data['datasets'][datasetIndex]['data'][dataIndex]
                
                            // Return tag
                            label = data['tag']
                        }
                        
                        return label;
                    },
                    
                    // Defines after label tooltip item
                    afterLabel: function(tooltipItem, data) {

                        // Init empty label 
                        var label = null;
                        
                        // Get dataset and data point index
                        datasetIndex = tooltipItem['datasetIndex']
                        dataIndex = tooltipItem['index']
                        data = data['datasets'][datasetIndex]['data'][dataIndex]

                        // If price, after label is price entry (y)
                        if (datasetIndex == 0) { 
                            label = data['y'].toFixed(2)  // rounded to 2 decimals
                        
                        // Else if media event, after label is time
                        } else {
                            
                            // Get time from dataset and convert to date string
                            var date = new Date(data['x'])
                            var options = {
                                hour: 'numeric',
                                minute: 'numeric',
                                second: 'numeric',
                                timezone: 'EST'
                            }
                            label = date.toLocaleString("en-US", options)
                        }
                        
                        return label;
                    }
                    
                }
            },
            
            // Set onclick handler
            onClick: function(evt) {
                var activeElement = cryptoChart.getElementAtEvent(evt)
                
                if (activeElement) {
                    
                    // Get dataset index and element index
                    var datasetIndex = activeElement[0]['_datasetIndex']
                    
                    // Only for media events dataset
                    if (datasetIndex == 1) {
                        var index = activeElement[0]['_index']

                        // Get url from data reference from active element
                        var url = activeElement[0]['_chart']['config']['data']['datasets'][datasetIndex]['data'][index]['url']
                        
                        // Open url in new window
                        window.open(url, '_blank')
                    }
                }
            }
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
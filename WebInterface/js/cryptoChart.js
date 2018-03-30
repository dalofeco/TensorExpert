/* 
    Yeah, document this properly... #TODO
*/


$(document).ready(function() {
    
    CryptoChart.fetchCryptoPrices()
    
})

var CryptoChart = {}

CryptoChart.fetchCryptoPrices = function() {
    
    $.ajax({
        type: "GET",
        url: "/data/prices",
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
    
    console.log(prices.length)
    
    
    // Get the canvas' context
    var ctx = document.getElementById("currency-chart-canvas").getContext("2d");
    
    // Create a new chart and define its data
    var cryptoChart = new Chart(ctx, {
        
        type: "line",
        data: {
            labels: timeStrings,
            datasets: [{
                label: "BTC-USD",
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
    
    
    
    
};
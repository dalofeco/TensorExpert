const webpack = require('webpack');


const config = {
    
    // Define react app entry point
    entry: __dirname + '/js/index.jsx',
    
    // Define bundle output
    output: {
        path: __dirname + '/dist',
        filename: 'bundle.js'
    },
    
    // Resolve only defined extensions
    resolve: {
        extensions: ['.js', '.jsx', '.css']   
    },
    
    "module": {
        
        // Add babel loader rule excluding node_modules
        rules: [
            {
                test: /\.jsx/,
                exclude: /node_modules/,
                use: 'babel-loader'
            }
        ]
    },
    
};


module.exports = config;
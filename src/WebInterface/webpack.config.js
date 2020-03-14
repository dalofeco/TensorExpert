const webpack = require("webpack");
const path = require("path");
const ExtractTextWebpackPlugin = require("extract-text-webpack-plugin");

const config = {
    mode: "development",
    entry: path.resolve(__dirname, "app/App.jsx"),
    output: {
        path: path.resolve(__dirname, "bundle/"),
        publicPath: "/bundle/",
        filename: "bundle.js"
    },
    module: {
        rules: [

            // jsx files
            {
                test: /\.jsx?$/,
                exclude: [path.resolve(__dirname, "node_modules")],
                loader: "babel-loader"
            },

            // sass and css and less files
            {
                test: /\.scss$|\.css$|\.less$/,
                use: ExtractTextWebpackPlugin.extract({
                    use: [
                        "css-loader", // translates CSS into CommonJS
                        "sass-loader", // compiles Sass to CSS, using Node Sass by default
                        'less-loader'
                    ]
                }),
            },

            // For image files
            {
                test: /\.jpe?g$|\.gif$|\.ico$|\.png$|\.svg$/,
                use: 'file-loader?name=[name].[ext]?[hash]'
            },

            // Next 3 for font files
            {
                test: /\.woff(2)?(\?v=[0-9]\.[0-9]\.[0-9])?$/,
                loader: 'url-loader?limit=10000&mimetype=application/font-woff'
            },
            {
                test: /\.(ttf|eot)(\?v=[0-9]\.[0-9]\.[0-9])?$/,
                loader: 'file-loader'
            },
            {
                test: /\.otf(\?.*)?$/,
                use: 'file-loader?name=/fonts/[name].[ext]&mimetype=application/font-otf'
            }
        ]
    },

    plugins: [
        // this handles the bundled .css output file
        new ExtractTextWebpackPlugin({
            filename: '[name].css',
        })
    ],

    resolve: {

        // Auto-resolve js and jsx extensions
        extensions: ['.js', '.jsx'],

        // Alias for semantic-ui theme.config mapping
        alias: {
            '../../theme.config$': path.join(__dirname, 'app/semantic/theme.config')
        }
    },

    devServer: {
        contentBase: path.resolve(__dirname, "bundle/"),
        historyApiFallback: true,
        compress: true,
        open: true
    }
};

module.exports = config;

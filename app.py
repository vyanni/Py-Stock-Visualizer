from flask import Flask, jsonify, request
from flask_cors import CORS
import plotly.express as px
import pandas as pd
import requests
import json

app = Flask(__name__)
CORS(app)

@app.route('/api/datasets')
def dataSettype():
    symbol = request.args.get('symbol', 'IBM')

    url = f'https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol={symbol}&interval=5min&apikey=BEQW3CPUDTKPFYEG&outputsize=full'
    response = requests.get(url)
    stockData = response.json()

    key_name = f'Time Series (5min)'
    time_series_data = stockData.get(key_name, {})

    if not time_series_data:
        return jsonify({'error': 'No data found'}), 400

    dataframe = pd.DataFrame.from_dict(time_series_data, orient='index')
    dataframe = dataframe.rename(columns={
        '1. open': 'Open',
        '2. high': 'High',
        '3. low': 'Low',
        '4. close': 'Close',
        '5. volume': 'Volume'
    })

    dataframe.index = pd.to_datetime(dataframe.index)
    dataframe = dataframe.astype(float).sort_index()
    dataframe = dataframe[['Open', 'High', 'Low', 'Close']]
    dataFigure = px.line(dataframe, x=dataframe.index, y='Close', title=f'{symbol} Price Over Time')
return jsonify({'plot': json.loads(dataFigure.to_json())})

if __name__ == '__main__':
    app.run(debug=True)

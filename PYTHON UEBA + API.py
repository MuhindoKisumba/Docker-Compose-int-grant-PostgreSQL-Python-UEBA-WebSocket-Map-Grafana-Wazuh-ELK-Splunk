import pandas as pd
import psycopg2
from sklearn.ensemble import IsolationForest
import requests
import json
import asyncio
import websockets
import datetime

DB_CONFIG = {"host":"postgres","database":"logistique","user":"postgres","password":"1234"}
TELEGRAM_TOKEN = "TON_BOT_TOKEN"
CHAT_ID = "TON_CHAT_ID"

# WebSocket clients
connected = set()

def fetch_logs():
    conn = psycopg2.connect(**DB_CONFIG)
    df = pd.read_sql("SELECT id, utilisateur_id, action, date_action, ip, country FROM logistique.audit_logs ORDER BY id DESC LIMIT 50", conn)
    conn.close()
    return df

def detect_anomalies(df):
    if df.empty: return []
    df['timestamp'] = pd.to_datetime(df['date_action']).astype(int)/10**9
    model = IsolationForest(contamination=0.02, random_state=42)
    df['anomaly'] = model.fit_predict(df[['utilisateur_id','timestamp']].values)
    anomalies = df[df['anomaly'] == -1]
    return anomalies

def send_alert(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(url,data={"chat_id":CHAT_ID,"text":message})

async def broadcast(message):
    if connected:
        await asyncio.wait([ws.send(message) for ws in connected])

async def websocket_handler(websocket, path):
    connected.add(websocket)
    try:
        while True:
            await asyncio.sleep(5)
            df = fetch_logs()
            anomalies = detect_anomalies(df)
            events = df.to_dict(orient='records')
            await broadcast(json.dumps(events))
            for _, row in anomalies.iterrows():
                msg=f" UEBA ALERT \nUser:{row['utilisateur_id']}\nAction:{row['action']}\nIP:{row['ip']}\nCountry:{row['country']}\nDate:{row['date_action']}"
                send_alert(msg)
    finally:
        connected.remove(websocket)

async def main():
    import websockets
    async with websockets.serve(websocket_handler,"0.0.0.0",6789):
        await asyncio.Future()

if __name__=="__main__":
    asyncio.run(main())
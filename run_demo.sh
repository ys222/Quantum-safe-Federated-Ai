#!/usr/bin/env bash
# Start server and two clients (local demo)
python server_fastapi.py &
SERVER_PID=$!
sleep 1
python client_fastapi.py --id 1 --rounds 3 &
python client_fastapi.py --id 2 --rounds 3 &
wait $SERVER_PID

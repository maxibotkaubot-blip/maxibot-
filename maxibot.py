services:
    - type: web
    name: maxibot
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: python maxibot.py
    envVars:
            - key: BOT_TOKEN
        sync: false
            - key: REPLICATE_API_TOKEN
        sync: false
            - key: ADMIN_ID
        sync: false

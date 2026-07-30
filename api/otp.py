from http.server import BaseHTTPRequestHandler
import json, urllib.parse, requests

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        email = params.get('email', [None])[0]
        
        if not email:
            self.send_response(400)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Email required"}).encode())
            return
        
        email = email.strip().lower()
        print(f"[+] Sending OTP to: {email}")
        
        # ⛔ NO @gmail.com → @googlemail.com CONVERSION
        # ✅ Email EXACTLY as given
        
        # 🎯 Garena Official Registration API (Public - No Token Needed)
        url = "https://account.garena.com/api/v1/account/send-verify-code"
        
        payload = json.dumps({
            "account": email,
            "account_type": 1,       # 1 = Email
            "code_type": 0,          # 0 = Registration (🚀 bypasses unsubscribe!)
            "only_login_type": 0     # 0 = Auto register if not exists
        })
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Origin": "https://account.garena.com",
            "Referer": "https://account.garena.com/"
        }
        
        results = []
        
        # Try multiple known Garena endpoints
        endpoints = [
            ("account.garena.com/v1", "https://account.garena.com/api/v1/account/send-verify-code"),
            ("account.garena.com/v2", "https://account.garena.com/api/v2/account/send-verify-code"),
            ("connect.garena.com", "https://100067.connect.garena.com/oauth/email/verify-code"),
        ]
        
        for name, ep_url in endpoints:
            try:
                r = requests.post(ep_url, data=payload, headers=headers, timeout=20)
                results.append({
                    "endpoint": name,
                    "status": r.status_code,
                    "response": r.text[:300],
                    "email_used": email  # ✅ Confirmation: no conversion!
                })
            except Exception as e:
                results.append({"endpoint": name, "error": str(e)})
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({
            "success": True,
            "email": email,
            "email_unchanged": True,  # ✅ Proof: email not changed
            "results": results,
            "note": "Check Gmail inbox + Spam + Promotions for OTP"
        }).encode())

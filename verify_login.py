import urllib.request
import urllib.parse
import json

def test_login():
    url = "https://apex-backend-l1cq.onrender.com/api/v1/auth/login"
    data = {
        "username": "admin@apex.edu",
        "password": "admin",
        "client_id": "default"
    }
    
    encoded_data = urllib.parse.urlencode(data).encode('utf-8')
    
    print(f"Attempting login to {url}...")
    req = urllib.request.Request(url, data=encoded_data, method='POST')
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    
    try:
        with urllib.request.urlopen(req) as response:
            status = response.getcode()
            body = response.read().decode('utf-8')
            print(f"Status Code: {status}")
            try:
                print(f"Response Body: {json.dumps(json.loads(body), indent=2)}")
            except:
                print(f"Response Body (not JSON): {body}")
                
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code}")
        print(f"Reason: {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"Error during request: {e}")

if __name__ == "__main__":
    test_login()

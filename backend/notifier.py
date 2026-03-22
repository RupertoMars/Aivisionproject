import datetime

def send_notification(shop_name, message):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] NOTIFICATION to {shop_name}: {message}"
    
    with open("notifications.log", "a") as f:
        f.write(log_entry + "\n")
    
    print(f">>> {log_entry}")
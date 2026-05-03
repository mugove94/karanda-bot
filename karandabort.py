# ==============================
# KARANDA WHATSAPP BOT (FLASK + TWILIO)
# ==============================

# Install requirements first:
# pip install flask twilio sqlite3

from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import sqlite3

app = Flask(__name__)

# ------------------------------
# DATABASE SETUP
# ------------------------------

def init_db():
    conn = sqlite3.connect('hospital.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS inquiries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    phone TEXT,
                    message TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )''')
    
    conn.commit()
    conn.close()

init_db()

# ------------------------------
# HELPER FUNCTIONS
# ------------------------------

def save_inquiry(phone, message):
    conn = sqlite3.connect('hospital.db')
    c = conn.cursor()
    c.execute("INSERT INTO inquiries (phone, message) VALUES (?, ?)", (phone, message))
    conn.commit()
    conn.close()

# ------------------------------
# MAIN BOT ROUTE
# ------------------------------

@app.route("/whatsapp", methods=['POST'])
def whatsapp_reply():
    incoming_msg = request.values.get('Body', '').lower()
    phone = request.values.get('From', '')

    resp = MessagingResponse()
    msg = resp.message()

    # Save all incoming messages
    save_inquiry(phone, incoming_msg)

    # MAIN MENU
    if incoming_msg in ["hi", "hello", "menu", "0"]:
        msg.body(
            "Welcome to Karanda Mission Hospital 👋\n"
            "Choose an option:\n"
            "1️⃣ Visiting Hours\n"
            "2️⃣ Available Services\n"
            "3️⃣ Emergency Contacts\n"
            "4️⃣ Talk to Staff"
        )

    # VISITING HOURS
    elif incoming_msg == "1" or "visit" in incoming_msg:
        msg.body(
            "🕒 Visiting Hours:\n"
            "Morning: 10:00 – 12:00\n"
            "Afternoon: 15:00 – 17:00\n\n"
            "Reply 0 for menu"
        )

    # SERVICES
    elif incoming_msg == "2" or "service" in incoming_msg:
        msg.body(
            "🏥 Available Services:\n"
            "- Outpatient\n"
            "- Maternity\n"
            "- Laboratory\n"
            "- Pharmacy\n"
            "- Inpatient Care\n\n"
            "Reply 0 for menu"
        )

    # EMERGENCY
    elif incoming_msg == "3" or "emergency" in incoming_msg:
        msg.body(
            "🚑 Emergency Contacts:
"
            "+263-774-082-211
"
            "+263-861-208-2211
"
            "+263-784-547-573 (WhatsApp only)

"
            "For urgent cases, please call immediately or come to the hospital.

"
            "Reply 0 for menu"
        )

    # TALK TO STAFF
    elif incoming_msg == "4" or "staff" in incoming_msg or "help" in incoming_msg:
        msg.body(
            "👩‍⚕️ A staff member will contact you shortly.
"
            "Please describe your issue."
        )

    # AUTO ROUTE EMERGENCY TO WHATSAPP NUMBER
    elif "emergency" in incoming_msg:
        # Forward alert (simulation - replace with real Twilio send if needed)
        alert_msg = f"EMERGENCY ALERT from {phone}: {incoming_msg}"
        print(alert_msg)  # replace with real forwarding logic

        msg.body(
            "🚑 Your emergency request has been forwarded immediately.
"
            "You may also contact directly:
"
            "+263-784-547-573 (WhatsApp)
"
            "+263-774-082-211
"
            "+263-861-208-2211"
        )

    # DEFAULT RESPONSE
    else:
        msg.body(
            "Sorry, I didn't understand that.\n"
            "Reply 0 to see menu."
        )

    return str(resp)


# ------------------------------
# ADMIN DASHBOARD (BASIC)
# ------------------------------

@app.route("/admin")
def admin_dashboard():
    conn = sqlite3.connect('hospital.db')
    c = conn.cursor()
    
    c.execute("SELECT * FROM inquiries ORDER BY timestamp DESC")
    data = c.fetchall()
    conn.close()

    html = "<h2>Karanda Hospital Inquiries</h2><table border=1>"
    html += "<tr><th>ID</th><th>Phone</th><th>Message</th><th>Time</th></tr>"

    for row in data:
        html += f"<tr><td>{row[0]}</td><td>{row[1]}</td><td>{row[2]}</td><td>{row[3]}</td></tr>"

    html += "</table>"
    return html

# ------------------------------
# HOME ROUTE (FOR RENDER)
# ------------------------------

@app.route("/")
def home():
    return "Karanda WhatsApp Bot is running"

# ------------------------------
# RUN APP
# ------------------------------

if __name__ == "__main__":
    app.run()

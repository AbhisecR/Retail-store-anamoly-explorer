import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

load_dotenv()

def send_detailed_email(anomaly_df, recipient_email, store_name="Store", plots=None,
                        subject="Retail Sales Anomaly Alert"):
    import matplotlib.pyplot as plt 
    if plots is None:
        plots = []

    if anomaly_df is None or anomaly_df.empty:
        return False, "No anomalies to send."

    sender_email = os.getenv("EMAIL", "youremail@example.com")
    sender_pass = os.getenv("EMAIL_PASS", "your-app-password")
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))

    truncated = anomaly_df.copy()
    note = "<p><i>Showing first 20 anomalies only</i></p>" if len(truncated) > 20 else ""
    if len(truncated) > 20:
        truncated = truncated.head(20)

    if "Date" in truncated.columns:
        truncated = truncated.copy()
        truncated["Date"] = truncated["Date"].astype(str)

    html_table = truncated.to_html(index=False, escape=False)

    date_min = str(anomaly_df["Date"].min().date()) if "Date" in anomaly_df.columns else "-"
    date_max = str(anomaly_df["Date"].max().date()) if "Date" in anomaly_df.columns else "-"

    body = f"""
    <html>
    <body>
        <h2>Anomaly Report for {store_name}</h2>
        <p>Total anomalies detected: <b>{len(anomaly_df)}</b></p>
        <p>Date Range: {date_min} to {date_max}</p>
        {note}
        <h3>Top Anomalies</h3>
        {html_table}
        <p><i>Probable causes are tagged under 'Cause'. Multi-store flags indicate systemic anomalies.</i></p>
        <br>
        <p>Regards,<br>Retail Anomaly Detection System</p>
    </body>
    </html>
    """

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html"))

    for i, fig in enumerate(plots):
        filename = f"anomaly_plot_{i+1}.png"
        fig.savefig(filename, bbox_inches="tight")
        with open(filename, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
        msg.attach(part)

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_pass)
            server.send_message(msg)
        return True, "Detailed email sent successfully!"
    except Exception as e:
        return False, f"Failed to send email: {e}"

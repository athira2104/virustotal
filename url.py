import requests
from tkinter import *
from tkinter import font
import os
import threading
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import subprocess
import time
import warnings

warnings.filterwarnings("ignore", category=DeprecationWarning)

# Replace with your own VirusTotal API key
api_key = 'ff91ea4919779857a8a477469ebc42297079b8f9fb2a784f41a2916af462eaaf'

def save_results_to_pdf(scan_id, scan_results, scan_results_table):
    try:
        pdf_path = os.path.join(os.getcwd(), "scan_results_url.pdf")
        doc = SimpleDocTemplate(pdf_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Title
        story.append(Paragraph("VirusTotal URL Scan Report", styles['Title']))
        story.append(Spacer(1, 12))

        # Details
        story.append(Paragraph(f"<b>Scan ID:</b> {scan_id}", styles['Normal']))
        story.append(Paragraph(f"<b>Date:</b> {scan_results.get('Scan Date', 'N/A')}", styles['Normal']))
        story.append(Paragraph(f"<b>Total Scanners:</b> {scan_results.get('Total Scanners', '0')}", styles['Normal']))
        story.append(Paragraph(f"<b>Positive Results:</b> {scan_results.get('Positive Scanners', '0')}", styles['Normal']))
        story.append(Spacer(1, 12))

        # Table Header
        table_data = [['Scanner', 'Result']]
        table_data.extend(scan_results_table)

        t = Table(table_data, colWidths=[300, 150])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
        ]))
        story.append(t)

        doc.build(story)
        if os.name == 'nt':
            os.startfile(pdf_path)
        else:
            subprocess.Popen(['open', pdf_path])
        return True
    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        return False

def pull_vt_results(scan_id, callback):
    try:
        params = {'apikey': api_key, 'resource': scan_id}
        response = requests.get('https://www.virustotal.com/vtapi/v2/url/report', params=params)
        
        if response.status_code == 204:
            callback("⏳ API Rate limit reached. Wait a minute.")
            return

        result = response.json()

        if result['response_code'] == 1:
            scan_results = {
                "Scan Date": result.get('scan_date', 'N/A'),
                "Total Scanners": str(result.get('total', 0)),
                "Positive Scanners": str(result.get('positives', 0))
            }
            scan_results_table = []

            if 'scans' in result:
                for scanner, scan_info in result['scans'].items():
                    res = scan_info.get('result', 'Clean')
                    scan_results_table.append([scanner, res if res else "Clean"])
            
            if not scan_results_table:
                scan_results_table = [["No data", "No detailed scanner info"]]

            if save_results_to_pdf(scan_id, scan_results, scan_results_table):
                callback("✅ Scan Complete! Report opened.")
            else:
                callback("❌ Report generated but failed to open.")
        elif result['response_code'] == -2:
            callback("⏳ Scan still in progress. Try again in 1 minute.")
        else:
            callback(f"ℹ️ No results found yet. (VT Code: {result.get('response_code')})")
    except Exception as e:
        callback(f"❌ Error: {str(e)}")

def start_url_scan_thread(url, callback):
    def run():
        try:
            params = {'apikey': api_key, 'url': url}
            response = requests.post('https://www.virustotal.com/vtapi/v2/url/scan', data=params)
            
            if response.status_code == 204:
                callback("⏳ API Rate limit reached. Try later.")
                return

            result = response.json()
            if result.get('response_code') == 1:
                scan_id = result['scan_id']
                callback("🔍 URL submitted. Retrieving reports...")
                time.sleep(2) # Brief wait
                pull_vt_results(scan_id, callback)
            else:
                callback("❌ Scan submission failed.")
        except Exception as e:
            callback(f"❌ Error: {str(e)}")

    threading.Thread(target=run, daemon=True).start()

def create_url_scanner_frame(parent):
    frame = Frame(parent, bg="#F4F7F6")
    
    header_frame = Frame(frame, bg="#2C3E50", height=80)
    header_frame.pack(fill="x", side="top")
    header_frame.pack_propagate(False)

    title_font = font.Font(family="Segoe UI", size=20, weight="bold")
    Label(header_frame, text="🌐 URL Security Scanner", font=title_font, bg="#2C3E50", fg="#FFFFFF").pack(pady=20)

    content_frame = Frame(frame, bg="#F4F7F6")
    content_frame.pack(fill="both", expand=True, padx=40, pady=40)

    Label(content_frame, text="Enter URL to Scan:", font=("Segoe UI", 14, "bold"), bg="#F4F7F6", fg="#2C3E50").pack(anchor="w", pady=(0, 10))

    entry_container = Frame(content_frame, bg="#FFFFFF", highlightbackground="#DCDCDC", highlightthickness=1)
    entry_container.pack(fill="x", pady=(0, 20))
    
    url_entry = Entry(entry_container, font=("Segoe UI", 14), bg="#FFFFFF", fg="#333333", relief="flat", borderwidth=0)
    url_entry.pack(fill="x", padx=10, pady=10)

    info_text = "✓ Scans performed via VirusTotal API\n✓ UI remains responsive during analysis"
    status_label = Label(content_frame, text=info_text, font=("Segoe UI", 10), bg="#F4F7F6", fg="#7F8C8D", justify="left")
    status_label.pack(anchor="w")

    def update_status(msg):
        color = "#3498DB" # Blue for info
        if "✅" in msg: color = "#27AE60"
        elif "❌" in msg: color = "#E74C3C"
        elif "⏳" in msg or "ℹ️" in msg: color = "#F39C12"
        
        parent.after(0, lambda: status_label.config(text=msg, fg=color))

    def on_scan_clicked():
        url = url_entry.get().strip()
        if not url:
            update_status("⚠️ Please enter a URL.")
            return
        
        update_status("🔍 Submitting to VirusTotal...")
        start_url_scan_thread(url, update_status)

    btn_frame = Frame(content_frame, bg="#F4F7F6")
    btn_frame.pack(fill="x", pady=20)

    Button(btn_frame, text="Start URL Scan", font=("Segoe UI", 12, "bold"), bg="#3498DB", fg="white", 
           activebackground="#2980B9", border=0, height=2, cursor="hand2", command=on_scan_clicked).pack(side="left", fill="x", expand=True, padx=(0, 10))

    Button(btn_frame, text="Clear", font=("Segoe UI", 12), bg="#95A5A6", fg="white", 
           activebackground="#7F8C8D", border=0, height=2, width=10, cursor="hand2", 
           command=lambda: [url_entry.delete(0, END), update_status(info_text)]).pack(side="left")

    return frame

if __name__ == "__main__":
    root = Tk()
    root.title("URL Scanner Test")
    root.geometry("800x600")
    f = create_url_scanner_frame(root)
    f.pack(fill="both", expand=True)
    root.mainloop()

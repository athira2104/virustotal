import requests
from tkinter import *
from tkinter import filedialog, messagebox, font
import os
import threading
import time
import subprocess
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

# Replace with your own VirusTotal API key
api_key = 'ff91ea4919779857a8a477469ebc42297079b8f9fb2a784f41a2916af462eaaf'

def save_results_to_pdf(scan_results):
    try:
        pdf_path = os.path.join(os.getcwd(), "scan_results_img.pdf")
        doc = SimpleDocTemplate(pdf_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Title
        story.append(Paragraph("VirusTotal Image Scan Report", styles['Title']))
        story.append(Spacer(1, 12))

        # Details
        scan_id = scan_results.get('scan_id', 'N/A')
        story.append(Paragraph(f"<b>Scan ID:</b> {scan_id}", styles['Normal']))
        story.append(Paragraph(f"<b>Date:</b> {scan_results.get('scan_date', 'N/A')}", styles['Normal']))
        story.append(Paragraph(f"<b>Total Scanners:</b> {scan_results.get('total', '0')}", styles['Normal']))
        story.append(Paragraph(f"<b>Positive Results:</b> {scan_results.get('positives', '0')}", styles['Normal']))
        story.append(Spacer(1, 12))

        # Table data
        table_data = [['Scanner', 'Result']]
        if 'scans' in scan_results:
            for scanner, scan_info in scan_results['scans'].items():
                res = scan_info.get('result', 'Clean')
                table_data.append([scanner, res if res else "Clean"])
        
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

def check_img_results(scan_id, callback):
    try:
        params = {'apikey': api_key, 'resource': scan_id}
        attempts = 0
        while attempts < 10:
            response = requests.get('https://www.virustotal.com/vtapi/v2/file/report', params=params)
            if response.status_code == 204:
                callback("⏳ API Rate limit reached. Waiting...")
                time.sleep(30)
                continue
                
            result = response.json()
            if result.get('response_code') == 1:
                if save_results_to_pdf(result):
                    callback("✅ Scan Complete! Report opened.")
                else:
                    callback("❌ Failed to generate report.")
                return
            elif result.get('response_code') == -2:
                callback(f"⏳ Analysis in progress (Trial {attempts+1})...")
                time.sleep(30)
                attempts += 1
            else:
                callback("ℹ️ Preliminary results not available yet.")
                time.sleep(30)
                attempts += 1
        
        callback("ℹ️ Scan is taking longer than expected. Check back later.")
    except Exception as e:
        callback(f"❌ Error: {str(e)}")

def start_img_scan_thread(file_path, callback):
    def run():
        try:
            with open(file_path, 'rb') as f:
                files = {'file': (os.path.basename(file_path), f)}
                params = {'apikey': api_key}
                response = requests.post('https://www.virustotal.com/vtapi/v2/file/scan', files=files, params=params)
                
                if response.status_code == 204:
                    callback("⏳ API Rate limit reached. Try later.")
                    return

                result = response.json()
                if result.get('response_code') == 1:
                    scan_id = result['scan_id']
                    callback("🔍 Image uploaded. Analyzing...")
                    check_img_results(scan_id, callback)
                else:
                    callback("❌ Upload failed.")
        except Exception as e:
            callback(f"❌ Error: {str(e)}")

    threading.Thread(target=run, daemon=True).start()

def create_img_scanner_frame(parent):
    frame = Frame(parent, bg="#F4F7F6")
    
    header_frame = Frame(frame, bg="#2C3E50", height=80)
    header_frame.pack(fill="x", side="top")
    header_frame.pack_propagate(False)

    title_font = font.Font(family="Segoe UI", size=20, weight="bold")
    Label(header_frame, text="🖼️ Image File Scanner", font=title_font, bg="#2C3E50", fg="#FFFFFF").pack(pady=20)

    content_frame = Frame(frame, bg="#F4F7F6")
    content_frame.pack(fill="both", expand=True, padx=40, pady=40)

    Label(content_frame, text="Select Image File:", font=("Segoe UI", 14, "bold"), bg="#F4F7F6", fg="#2C3E50").pack(anchor="w", pady=(0, 10))

    entry_container = Frame(content_frame, bg="#FFFFFF", highlightbackground="#DCDCDC", highlightthickness=1)
    entry_container.pack(fill="x", pady=(0, 20))
    
    file_text_entry = Text(entry_container, height=2, font=("Segoe UI", 12), bg="#FFFFFF", fg="#333333", relief="flat", borderwidth=0)
    file_text_entry.pack(fill="x", padx=10, pady=10)

    info_text = "✓ Scans performed via VirusTotal API\n✓ UI remains responsive during analysis\n✓ Supports: PNG, JPG, JPEG, GIF"
    status_label = Label(content_frame, text=info_text, font=("Segoe UI", 10), bg="#F4F7F6", fg="#7F8C8D", justify="left")
    status_label.pack(anchor="w")

    def browse_file():
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif")])
        if file_path:
            file_text_entry.delete(1.0, END)
            file_text_entry.insert(1.0, file_path)

    def update_status(msg):
        color = "#3498DB" # Blue for info
        if "✅" in msg: color = "#27AE60"
        elif "❌" in msg: color = "#E74C3C"
        elif "⏳" in msg: color = "#F39C12"
        
        parent.after(0, lambda: status_label.config(text=msg, fg=color))

    def on_scan_clicked():
        file_path = file_text_entry.get("1.0", "end-1c").strip()
        if not os.path.isfile(file_path):
            update_status("⚠️ Please select a valid file.")
            return
        
        valid_ext = ('.png', '.jpg', '.jpeg', '.gif')
        if not file_path.lower().endswith(valid_ext):
            update_status("⚠️ Unsupported image format.")
            return

        update_status("🔍 Preparing upload...")
        start_img_scan_thread(file_path, update_status)

    btn_frame = Frame(content_frame, bg="#F4F7F6")
    btn_frame.pack(fill="x", pady=20)

    Button(btn_frame, text="📁 Browse", font=("Segoe UI", 12, "bold"), bg="#95A5A6", fg="white", 
           activebackground="#7F8C8D", border=0, width=12, height=2, cursor="hand2", command=browse_file).pack(side="left", padx=(0, 10))

    Button(btn_frame, text="🔍 Scan", font=("Segoe UI", 12, "bold"), bg="#3498DB", fg="white", 
           activebackground="#2980B9", border=0, height=2, cursor="hand2", command=on_scan_clicked).pack(side="left", fill="x", expand=True, padx=(0, 10))

    Button(btn_frame, text="Clear", font=("Segoe UI", 12), bg="#ECf0F1", fg="#2C3E50", 
           activebackground="#DCDCDC", border=0, width=10, height=2, cursor="hand2", 
           command=lambda: [file_text_entry.delete(1.0, END), update_status(info_text)]).pack(side="left")

    return frame

if __name__ == "__main__":
    root = Tk()
    root.title("Image Scanner Test")
    root.geometry("800x600")
    f = create_img_scanner_frame(root)
    f.pack(fill="both", expand=True)
    root.mainloop()

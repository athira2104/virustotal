import requests
from tkinter import *
from tkinter import filedialog, messagebox, font
from fpdf import FPDF
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import warnings
import time
import yara
import os

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# Function to scan the selected PDF file
def scan_pdf():
    file_path = file_text.get("1.0", "end-1c").strip()

    # Check if a file path is provided
    if not file_path:
        messagebox.showerror("Error", "Please select a PDF file.")
        return
    
    try:
        # Perform YARA rule-based malware scanning
        yara_rule_file = os.path.join(script_dir, 'pdf_rule.yara')
        rules = yara.compile(filepath=yara_rule_file)

        with open(file_path, 'rb') as pdf_file:
            pdf_data = pdf_file.read()

        matches = rules.match(data=pdf_data)

        if matches:
            # Construct message with matched rules
            alert_message = "Malware detected in the PDF file!\\n\\nMatched rules:\\n"
            for match in matches:
                alert_message += f"- {match.rule}\\n"
            
            messagebox.showinfo("Malware Detected", alert_message)
        else:
            messagebox.showinfo("No Malware Detected", "No malware detected in the PDF file.")
    
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred during scanning: {str(e)}")



def create_pdf_scanner_frame(parent):
    frame = Frame(parent, bg="#F4F7F6")
    
    header_frame = Frame(frame, bg="#2C3E50", height=80)
    header_frame.pack(fill="x", side="top")
    header_frame.pack_propagate(False)

    title_font = font.Font(family="Segoe UI", size=20, weight="bold")
    Label(header_frame, text="📄 PDF Document Scanner", font=title_font, bg="#2C3E50", fg="#FFFFFF").pack(pady=20)

    content_frame = Frame(frame, bg="#F4F7F6")
    content_frame.pack(fill="both", expand=True, padx=40, pady=40)

    Label(content_frame, text="Select PDF File:", font=("Segoe UI", 14, "bold"), bg="#F4F7F6", fg="#2C3E50").pack(anchor="w", pady=(0, 10))

    entry_container = Frame(content_frame, bg="#FFFFFF", highlightbackground="#DCDCDC", highlightthickness=1)
    entry_container.pack(fill="x", pady=(0, 20))
    
    file_text_entry = Text(entry_container, height=2, font=("Segoe UI", 12), bg="#FFFFFF", fg="#333333", relief="flat", borderwidth=0)
    file_text_entry.pack(fill="x", padx=10, pady=10)

    def browse_pdf():
        file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if file_path:
            file_text_entry.delete(1.0, END)
            file_text_entry.insert(1.0, file_path.replace('/', '\\\\'))

    info_text = "✓ Uses YARA rules for malware detection\n✓ Fast offline scanning\n✓ No API key required"
    status_label = Label(content_frame, text=info_text, font=("Segoe UI", 10), bg="#F4F7F6", fg="#7F8C8D", justify="left")
    status_label.pack(anchor="w")

    def scan_button_clicked():
        file_path = file_text_entry.get("1.0", "end-1c").strip()
        if not file_path:
            messagebox.showerror("Error", "Please select a PDF file.")
            return
        
        status_label.config(text="🔍 Analyzing PDF with YARA rules...", fg="#3498DB")
        parent.update_idletasks()
        
        try:
            yara_rule_file = os.path.join(script_dir, 'pdf_rule.yara')
            rules = yara.compile(filepath=yara_rule_file)
            with open(file_path, 'rb') as pdf_file:
                pdf_data = pdf_file.read()
            matches = rules.match(data=pdf_data)

            if matches:
                alert_message = "Malware detected!\\n\\nMatched rules:\\n" + "\\n".join([f"- {m.rule}" for m in matches])
                status_label.config(text="🚨 MALWARE DETECTED!", fg="#E74C3C")
                messagebox.showinfo("Malware Detected", alert_message)
            else:
                status_label.config(text="✅ PDF is Clean. No malware detected.", fg="#27AE60")
                messagebox.showinfo("Safe", "No malware detected in the PDF file.")
        except Exception as e:
            status_label.config(text=f"❌ Error: {str(e)}", fg="#E74C3C")
            messagebox.showerror("Error", str(e))

    def clear_scan():
        file_text_entry.delete(1.0, END)
        status_label.config(text=info_text, fg="#7F8C8D")

    btn_frame = Frame(content_frame, bg="#F4F7F6")
    btn_frame.pack(fill="x", pady=20)

    browse_btn = Button(btn_frame, text="📁 Browse", font=("Segoe UI", 12, "bold"), bg="#95A5A6", fg="white", 
                        activebackground="#7F8C8D", border=0, width=12, height=2, cursor="hand2", command=browse_pdf)
    browse_btn.pack(side="left", padx=(0, 10))

    scan_btn = Button(btn_frame, text="🔍 Scan", font=("Segoe UI", 12, "bold"), bg="#3498DB", fg="white", 
                       activebackground="#2980B9", border=0, height=2, cursor="hand2", command=scan_button_clicked)
    scan_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))

    clear_btn = Button(btn_frame, text="Clear", font=("Segoe UI", 12), bg="#ECf0F1", fg="#2C3E50", 
                        activebackground="#DCDCDC", border=0, width=10, height=2, cursor="hand2", command=clear_scan)
    clear_btn.pack(side="left")

    return frame

if __name__ == "__main__":
    root = Tk()
    root.title("PDF Scanner Test")
    root.geometry("800x600")
    f = create_pdf_scanner_frame(root)
    f.pack(fill="both", expand=True)
    root.mainloop()

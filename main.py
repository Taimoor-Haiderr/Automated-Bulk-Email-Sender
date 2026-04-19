import tkinter as tk
from tkinter import ttk, messagebox
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import csv
import json
import os
import time
from datetime import datetime

class BulkEmailSender:
    def __init__(self, root):
        self.root = root
        self.root.title("Automated Bulk Email Sender ")
        self.root.geometry("1100x780")
        self.root.configure(bg="#f1f5f9")

        self.contacts = []
        self.history = []
        self.templates = self.get_templates()

        # Variables
        self.sender_email = tk.StringVar(value="By User")
        self.app_password = tk.StringVar()
        self.subject = tk.StringVar(value="Welcome to {company}!")

        self.create_files()
        self.create_gui()

    def get_templates(self):
        return [
            {"name": "Welcome Email",
             "subject": "Welcome to {company}!",
             "body": "Hello {name},\n\nWe are excited to welcome you to {company}!"
                     "\nLooking forward to working with you.\n\nBest regards,\nYour Team"},
            {"name": "Invitation",
             "subject": "You are invited, {name}!",
             "body": "Hi {name},\n\nYou are cordially invited to our special event at {company}."
                     "\nWe hope to see you there.\n\nRegards,\nTeam"},
            {"name": "Follow-up",
             "subject": "Quick follow-up from {company}",
             "body": "Hello {name},\n\nJust checking in to see how things are going at {company}."
                     "\nAny questions? Feel free to reach out.\n\nBest regards,\nYour Team"}
        ]

    def create_files(self):
        """Create empty CSV and JSON files so you can add your own data"""
        csv_path = "contacts.csv"
        json_path = "contacts.json"

        # Create CSV with only headers if it doesn't exist
        if not os.path.exists(csv_path):
            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["name", "email", "company"])
            print("contacts.csv - Add your data now")

        # Create JSON with empty list if it doesn't exist
        if not os.path.exists(json_path):
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump([], f, indent=2)
            print("contacts.json - Add your data now")


    def create_gui(self):
        # Header
        header = tk.Frame(self.root, bg="#1e3a8a", height=95)
        header.pack(fill=tk.X)
        tk.Label(header, text="✉ Bulk Email Sender", font=("Helvetica", 26, "bold"),
                 bg="#1e3a8a", fg="white").pack(pady=25)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        self.create_send_tab()
        self.create_contacts_tab()
        self.create_templates_tab()
        self.create_history_tab()

    def create_send_tab(self):
        tab = ttk.Frame(self.notebook, padding=30)
        self.notebook.add(tab, text=" Send Email ")

        # Credentials
        cred = ttk.LabelFrame(tab, text=" Gmail Credentials ", padding=20)
        cred.pack(fill=tk.X, pady=15)

        ttk.Label(cred, text="Your Gmail:").grid(row=0, column=0, sticky="w", pady=10)
        ttk.Entry(cred, textvariable=self.sender_email, width=52).grid(row=0, column=1,
                                                                       pady=10, padx=20)

        ttk.Label(cred, text="App Password:").grid(row=1, column=0, sticky="w", pady=10)
        ttk.Entry(cred, textvariable=self.app_password, show="*", width=52).grid(row=1,
                                                                                 column=1, pady=10, padx=20)

        (ttk.Label(cred, text="⚠ Use Gmail App Password only", foreground="#f59e0b").
         grid(row=2, column=1, sticky="w", pady=5))

        # Medium Send Button
        send_btn = tk.Button(tab, text=" SEND EMAIL(S)", font=("Helvetica", 14, "bold"),
                            bg="#1e40af", fg="white", height=2, width=28, command=self.start_sending)
        send_btn.pack(pady=25)

        # Email Content
        content = ttk.LabelFrame(tab, text=" Email Content ", padding=20)
        content.pack(fill=tk.X, pady=10)

        ttk.Label(content, text="Subject:").grid(row=0, column=0, sticky="w", pady=12)
        ttk.Entry(content, textvariable=self.subject, width=68).grid(row=0, column=1, pady=12, padx=20)

        ttk.Label(content, text="Message:").grid(row=1, column=0, sticky="nw", pady=12)
        self.msg_text = tk.Text(content, height=13, width=68, font=("Helvetica", 11))
        self.msg_text.grid(row=1, column=1, pady=12, padx=20)
        self.msg_text.insert("1.0", "Hello {name},\n\nWe are excited to have you at {company}!"
                                    "\nLooking forward to working together.\n\nBest regards,\nYour Team")

        ttk.Label(content, text="💡 Use {name} and {company} for personalization",
                 foreground="#64748b").grid(row=2, column=1, sticky="w", pady=8)

    def create_contacts_tab(self):
        tab = ttk.Frame(self.notebook, padding=30)
        self.notebook.add(tab, text=" Contacts ")

        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill=tk.X, pady=15)

        ttk.Button(btn_frame, text=" Load contacts.csv", command=self.load_csv).pack(side=tk.LEFT, padx=8)
        ttk.Button(btn_frame, text=" Load contacts.json", command=self.load_json).pack(side=tk.LEFT, padx=8)

        self.tree = ttk.Treeview(tab, columns=("name", "email", "company"), show="headings", height=20)
        self.tree.heading("name", text="Name")
        self.tree.heading("email", text="Email")
        self.tree.heading("company", text="Company")
        self.tree.column("email", width=340)
        self.tree.pack(fill=tk.BOTH, expand=True, pady=15)

    def load_csv(self):
        self.load_file("contacts.csv")

    def load_json(self):
        self.load_file("contacts.json")

    def load_file(self, filename):
        if not os.path.exists(filename):
            messagebox.showerror("File Missing", f"{filename} not found!"
                                                 f"\nPlease add your data first.")
            return
        try:
            if filename.endswith(".csv"):
                with open(filename, newline="", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    self.contacts = [row for row in reader if row.get("email")]
            else:
                with open(filename, encoding="utf-8") as f:
                    self.contacts = json.load(f)

            self.refresh_tree()
            messagebox.showinfo("Success", f" Loaded {len(self.contacts)} contacts!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file:\n{str(e)}")

    def refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for c in self.contacts:
            self.tree.insert("", "end", values=(
                c.get("name", ""), c.get("email", ""), c.get("company", "")
            ))

    def create_templates_tab(self):
        tab = ttk.Frame(self.notebook, padding=30)
        self.notebook.add(tab, text=" Templates ")

        ttk.Label(tab, text="Choose a Template", font=("Helvetica", 13, "bold")).pack(anchor="w", pady=10)

        self.template_combo = ttk.Combobox(tab, values=[t["name"] for t in self.templates],
                                          state="readonly", width=45)
        self.template_combo.pack(fill=tk.X, pady=10)

        ttk.Button(tab, text="✔ Apply This Template", command=self.apply_template).pack(pady=20)

    def apply_template(self):
        selected = self.template_combo.get()
        if not selected:
            messagebox.showwarning("Select", "Please select a template.")
            return
        template = next((t for t in self.templates if t["name"] == selected), None)
        if template:
            self.subject.set(template["subject"])
            self.msg_text.delete("1.0", tk.END)
            self.msg_text.insert("1.0", template["body"])
            self.notebook.select(0)
            messagebox.showinfo("Applied", f"'{selected}' applied successfully!")

    def create_history_tab(self):
        tab = ttk.Frame(self.notebook, padding=30)
        self.notebook.add(tab, text=" History ")

        ttk.Label(tab, text="Sent Email History", font=("Helvetica", 13, "bold")).pack(anchor="w", pady=10)

        self.history_tree = ttk.Treeview(tab, columns=("time", "recipient", "subject", "status"),
                                         show="headings", height=20)
        self.history_tree.heading("time", text="Time")
        self.history_tree.heading("recipient", text="Recipient")
        self.history_tree.heading("subject", text="Subject")
        self.history_tree.heading("status", text="Status")
        self.history_tree.column("time", width=160)
        self.history_tree.column("recipient", width=300)
        self.history_tree.pack(fill=tk.BOTH, expand=True, pady=15)

        ttk.Button(tab, text="Refresh", command=self.refresh_history).pack(pady=10)

    def refresh_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        for entry in reversed(self.history[-50:]):
            self.history_tree.insert("", "end", values=(
                entry.get("timestamp", ""),
                entry.get("recipient", ""),
                entry.get("subject", "")[:55],
                entry.get("status", "Sent")
            ))

    def start_sending(self):
        if not self.app_password.get().strip():
            messagebox.showwarning("Missing", "Please enter App Password")
            return
        if not self.contacts:
            messagebox.showwarning("No Contacts", "Please load contacts first from Contacts tab")
            return

        sender = self.sender_email.get().strip()
        password = self.app_password.get().strip()

        sent_count = 0
        for contact in self.contacts:
            email = contact.get("email", "").strip()
            if not email:
                continue

            name = contact.get("name", "User")
            company = contact.get("company", "Company")

            current_subject = self.subject.get().replace("{name}", name).replace("{company}", company)
            current_body = (self.msg_text.get("1.0", tk.END).strip().replace("{name}", name)
                            .replace("{company}", company))

            success = False
            for attempt in range(3):   # Retry 3 times
                try:
                    msg = MIMEMultipart()
                    msg["From"] = sender
                    msg["To"] = email
                    msg["Subject"] = current_subject
                    msg.attach(MIMEText(current_body, "plain"))

                    with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
                        server.starttls()
                        server.login(sender, password)
                        server.send_message(msg)

                    success = True
                    break
                except Exception as e:
                    print(f"Attempt {attempt+1} failed for {email}: {e}")
                    time.sleep(2)

            status = "Sent" if success else "Failed"
            if success:
                sent_count += 1

            self.history.append({
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "recipient": email,
                "subject": current_subject,
                "status": status
            })

        # Auto save history to history.json
        try:
            with open("history.json", "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=2)
        except Exception as e:
            print("Could not save history:", e)

        self.refresh_history()
        self.notebook.select(3)  # Switch to History tab

        messagebox.showinfo("Completed",
            f" Bulk Email sending finished!\n\n"
            f"Successfully sent: {sent_count}/{len(self.contacts)}\n"
            f"History saved in history.json")

if __name__ == "__main__":
    root = tk.Tk()
    app = BulkEmailSender(root)
    root.mainloop()
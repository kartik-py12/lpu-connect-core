import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import requests
import urllib3
import subprocess
import time
import re
import threading
import sys
import os
import ctypes
import json

# --- CONFIGURATION ---
LOGIN_URL = "https://internet.lpu.in/24online/servlet/E24onlineHTTPClient"
TARGET_NETWORKS = ["LPU", "Hostel"]
CONFIG_FILE = "lpu_config.json"

# --- THEME SETUP ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- HELPER: RESOURCES ---
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def get_config_path():
    if getattr(sys, 'frozen', False):
        application_path = os.path.dirname(sys.executable)
    else:
        application_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(application_path, CONFIG_FILE)

class LPUConnectApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("LPU Connect v2.1")
        self.geometry("400x520")
        self.resizable(False, False)
        
        try:
            self.iconbitmap(resource_path("appicon.ico"))
        except:
            pass

        # --- UI LAYOUT ---
        self.title_label = ctk.CTkLabel(self, text="LPU Connect", font=("Inter", 24, "bold"), text_color="white")
        self.title_label.pack(pady=(30, 5))
        
        self.subtitle = ctk.CTkLabel(self, text="Secure Campus Login", font=("Inter", 12), text_color="gray")
        self.subtitle.pack(pady=(0, 20))

        self.main_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#1a1a1a")
        self.main_frame.pack(pady=10, padx=20, fill="x")

        # Username Input
        self.user_entry = ctk.CTkEntry(self.main_frame, placeholder_text="Registration ID (e.g. 12307285)", 
                                       height=40, border_color="#333333", fg_color="#0a0a0a")
        self.user_entry.pack(pady=(20, 10), padx=20, fill="x")

        # Password Input
        self.pass_entry = ctk.CTkEntry(self.main_frame, placeholder_text="Password", show="*", 
                                       height=40, border_color="#333333", fg_color="#0a0a0a")
        self.pass_entry.pack(pady=(0, 20), padx=20, fill="x")

        # Connect Button
        self.btn_connect = ctk.CTkButton(self, text="Connect Now", font=("Inter", 14, "bold"),
                                         height=45, corner_radius=8, fg_color="#3b82f6", hover_color="#2563eb",
                                         command=self.start_process)
        self.btn_connect.pack(pady=20, padx=40, fill="x")

        # Log Box (Read Only logic handled in log() function)
        self.log_box = ctk.CTkTextbox(self, height=120, corner_radius=10, 
                                      fg_color="#0d0d0d", text_color="#00ff00", font=("Consolas", 10))
        self.log_box.pack(pady=10, padx=20, fill="x")
        self.log_box.configure(state="disabled") # Start disabled
        self.log("System Ready...")
        
        self.load_credentials()

    def log(self, message):
        # Temporarily enable to write, then disable again
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"> {message}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def load_credentials(self):
        config_path = get_config_path()
        if os.path.exists(config_path):
            try:
                with open(config_path, "r") as f:
                    data = json.load(f)
                    self.user_entry.insert(0, data.get("username", ""))
                    self.pass_entry.insert(0, data.get("password", ""))
            except: pass

    def save_credentials(self):
        data = {"username": self.user_entry.get(), "password": self.pass_entry.get()}
        try:
            with open(get_config_path(), "w") as f:
                json.dump(data, f)
        except Exception as e:
            self.log(f"Save Error: {e}")

    def start_process(self):
        self.save_credentials()
        if not self.user_entry.get() or not self.pass_entry.get():
            self.log("Error: Missing Credentials")
            return

        self.btn_connect.configure(state="disabled", text="Connecting...", fg_color="#222222")
        threading.Thread(target=self.run_connection_logic).start()

    def run_connection_logic(self):
        self.log("Initializing Handshake...")
        
        # 1. Try connecting to WiFi hardware
        wifi_result = self.connect_to_best_wifi()
        
        # 2. Check if we are ALREADY online (browser might have done it)
        if self.check_internet():
            self.log("✅ Already Connected to Internet!")
            self.btn_connect.configure(state="normal", text="Connected", fg_color="#10b981")
            return

        # 3. If not online, try logging in
        if wifi_result:
            self.login_to_lpu()
        else:
            self.log("Failed: No Network Found")
            self.btn_connect.configure(state="normal", text="Connect Now", fg_color="#3b82f6")

    def check_internet(self):
        try:
            # Quick ping to Google to see if internet works
            requests.get("http://www.google.com", timeout=3)
            return True
        except:
            return False

    def get_visible_networks(self):
        try:
            result = subprocess.run("netsh wlan show networks", shell=True, capture_output=True, text=True)
            return [ssid.strip() for ssid in re.findall(r"SSID \d+ : (.+)", result.stdout)]
        except: return []

    def get_saved_profiles(self):
        try:
            result = subprocess.run("netsh wlan show profiles", shell=True, capture_output=True, text=True)
            return [p.strip() for p in re.findall(r"All User Profile\s+:\s+(.+)", result.stdout)]
        except: return []

    def connect_to_best_wifi(self):
        self.log("Scanning Airwaves...")
        visible = self.get_visible_networks()
        saved = self.get_saved_profiles()
        targets = [net for net in visible if net in saved]

        target_wifi = next((t for t in targets if any(x in t.lower() for x in TARGET_NETWORKS)), targets[0] if targets else None)
        
        if not target_wifi: return False

        self.log(f"Target Locked: {target_wifi}")
        subprocess.run(f'netsh wlan connect name="{target_wifi}"', shell=True, capture_output=True)
        
        self.log("Obtaining IP (10s)...") 
        time.sleep(10) # Increased to 10s for stability
        return True

    def login_to_lpu(self):
        user = self.user_entry.get()
        pwd = self.pass_entry.get()
        
        # --- FIX: AUTO APPEND DOMAIN ---
        if "@" not in user:
            user = f"{user}@lpu.com"
            self.log(f"Auto-corrected ID to: {user}")

        payload = {'mode': '191', 'username': user, 'password': pwd, 'producttype': '0', 'url': ''}
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        
        try:
            self.log("Sending Auth Packets...")
            # Reduced timeout slightly so it doesn't hang if server is dead
            response = requests.post(LOGIN_URL, data=payload, headers=headers, verify=False, timeout=8)
            
            resp_text = response.text.lower()
            if "successfully logged in" in resp_text:
                self.log("SUCCESS: Access Granted 🔓")
                self.btn_connect.configure(state="normal", text="Connected", fg_color="#10b981")
            elif "maximum login limit reached" in resp_text:
                self.log("Failed: Max Login Limit Reached")
                self.btn_connect.configure(state="normal", text="Retry", fg_color="#ef4444")
            elif "invalid username" in resp_text or "password" in resp_text:
                self.log("Auth Failed. Check Password.")
                self.btn_connect.configure(state="normal", text="Retry", fg_color="#ef4444")
            else:
                self.log(f"Server Response: {response.status_code}")
                self.btn_connect.configure(state="normal", text="Retry", fg_color="#3b82f6")
        except Exception as e:
            self.log("Server Unreachable (Check WiFi Signal)")
            self.btn_connect.configure(state="normal", text="Retry", fg_color="#3b82f6")

if __name__ == "__main__":
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('kartik.lpu.connect.v2.1')
    app = LPUConnectApp()
    app.mainloop()
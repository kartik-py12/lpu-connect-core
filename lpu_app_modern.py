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
# This list covers all networks containing these keywords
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

    def get_current_wifi(self):
        """Returns the SSID of the currently connected WiFi network."""
        try:
            # We use netsh to find the current connection
            result = subprocess.run("netsh wlan show interfaces", shell=True, capture_output=True, text=True)
            # Regex to find "SSID : Name"
            match = re.search(r"^\s*SSID\s*:\s*(.+)$", result.stdout, re.MULTILINE)
            if match:
                return match.group(1).strip()
        except:
            pass
        return None

    def run_connection_logic(self):
        self.log("Initializing Handshake...")
        
        # --- STEP 1: SMART NETWORK SWITCHING ---
        current_ssid = self.get_current_wifi()
        wifi_connected = False

        # Check if we are ALREADY on a target network (matches 'LPU' or 'Hostel')
        if current_ssid and any(target.lower() in current_ssid.lower() for target in TARGET_NETWORKS):
            self.log(f"Already on target WiFi: {current_ssid}")
            wifi_connected = True
        else:
            # We are on the wrong network (or disconnected). Switch now.
            if current_ssid:
                self.log(f"Wrong Network ({current_ssid}). Switching...")
            else:
                self.log("WiFi Disconnected. Connecting...")
                
            wifi_connected = self.connect_to_best_wifi()

        # --- STEP 2: INTERNET CHECK (REAL) ---
        # We perform the check even if we just switched, to confirm status.
        if self.check_internet():
            self.log("✅ Already Connected to Internet!")
            self.btn_connect.configure(state="normal", text="Connected", fg_color="#10b981")
            return

        # --- STEP 3: LOGIN SEQUENCE ---
        # If we have a valid WiFi connection but NO internet, we must log in.
        if wifi_connected:
            self.log("⚠️ Online but Auth Required. Logging in...")
            self.login_to_lpu()
        else:
            self.log("Failed: Could not connect to LPU WiFi")
            self.btn_connect.configure(state="normal", text="Connect Now", fg_color="#3b82f6")

    def check_internet(self):
        """
        Robust check: uses generate_204 to detect captive portals.
        Returns True ONLY if we have full internet access.
        """
        try:
            # This URL returns HTTP 204 (No Content) if successful.
            # If intercepted by LPU Login Page, it will return HTTP 200.
            url = "http://www.gstatic.com/generate_204"
            response = requests.get(url, timeout=3)
            
            if response.status_code == 204:
                return True
            else:
                return False # We got a page (login portal), so we are NOT connected.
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

        # Finds the first network that contains "LPU" or "Hostel"
        target_wifi = next((t for t in targets if any(x.lower() in t.lower() for x in TARGET_NETWORKS)), targets[0] if targets else None)
        
        if not target_wifi: return False

        self.log(f"Target Locked: {target_wifi}")
        subprocess.run(f'netsh wlan connect name="{target_wifi}"', shell=True, capture_output=True)
        
        self.log("Obtaining IP (8s)...") 
        time.sleep(8) 
        return True

    def login_to_lpu(self):
        user = self.user_entry.get()
        pwd = self.pass_entry.get()
        
        # Auto-append domain if missing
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
                # Even if the text doesn't match, we check internet one last time
                if self.check_internet():
                     self.log("SUCCESS: Access Granted 🔓")
                     self.btn_connect.configure(state="normal", text="Connected", fg_color="#10b981")
                else:
                     self.btn_connect.configure(state="normal", text="Retry", fg_color="#3b82f6")
        except Exception as e:
            self.log("Server Unreachable (Check WiFi Signal)")
            self.btn_connect.configure(state="normal", text="Retry", fg_color="#3b82f6")

if __name__ == "__main__":
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('kartik.lpu.connect.v2.1')
    except:
        pass
    app = LPUConnectApp()
    app.mainloop()
<div align="center">
  
  <h1>⚡ LPU Connect Core</h1>
  
  <img src="https://github.com/kartik-py12/lpu-connect-web/raw/main/public/banner.png" alt="LPU Connect Banner" width="100%" />

  <br />
  <br />

  
  <p>
    <strong>Zero-Latency WiFi Automation for LPU Campus.</strong>
  </p>

  <p>
    <a href="https://net.kartik.live"><strong>Download App (v2.1)</strong></a> · 
    <a href="#-installation-for-developers"><strong>View Source</strong></a> · 
    <a href="../../issues"><strong>Report Bug</strong></a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge&logo=none" alt="Version" />
    <img src="https://img.shields.io/badge/platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Platform" />
    <img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" alt="License" />
    <img src="https://img.shields.io/badge/built%20with-Python%20%7C%20CustomTkinter-FFD43B?style=for-the-badge&logo=python&logoColor=black" alt="Built With" />
  </p>
</div>

<br />

## 🚀 About The Project

**LPU Connect** is an open-source utility designed to solve the daily friction of connecting to the university network. 

Instead of manually selecting the strongest WiFi network and fighting with the captive portal login page every time you open your laptop, LPU Connect handles the entire handshake in the background. It scans the airwaves, connects to the optimal access point (AP), and authenticates your session via direct API requests—bypassing browser latency entirely.

### ✨ Key Features

* **📡 Smart Scanning:** Automatically detects and prioritizes LPU networks (`LPU Wireless`, `Hostel Wi-Fi`) over others.
* **⚡ Zero-Latency Login:** Uses direct HTTP post requests to authenticate, skipping the slow web portal loading time.
* **🔐 Credential Vault:** Your ID and Password are securely stored locally on your machine.
* **🎨 Modern Dark UI:** A sleek, "hacker-style" interface built with CustomTkinter that matches Windows 11 dark mode.
* **🛡️ Auto-Retry Logic:** Intelligent connection handling that retries if the handshake fails or the server is busy.
* **📂 Lightweight:** Compiles to a single `<20MB` executable with zero dependencies for the end user.


---

## 🛠️ Installation (For Developers)

If you want to modify the source code or build it yourself, follow these steps.

### Prerequisites

* Python 3.10+
* Windows 10/11 (Required for `netsh` commands)

### Setup

1.  **Clone the Repo**
    ```bash
    git clone [https://github.com/yourusername/lpu-connect-core.git](https://github.com/yourusername/lpu-connect-core.git)
    cd lpu-connect-core
    ```

2.  **Install Dependencies**
    ```bash
    pip install customtkinter requests urllib3 Pillow
    ```

3.  **Run the Source**
    ```bash
    python lpu_app_modern.py
    ```

---

## 📦 Building the Executable

We use **PyInstaller** to compile the Python source into a standalone `.exe`.

```bash
# Build command (Windows)
python -m PyInstaller --noconsole --onefile --icon="appicon.ico" --add-data "appicon.ico;." --collect-all customtkinter --hidden-import=PIL --hidden-import=PIL.Image --name "LPU_Connect_v2.1" lpu_app_modern.py
```
The final binary will be located in the `dist/` folder.

---

## 🤝 Contributing

Contributions are what make the open-source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

1. **Fork** the Project
2. **Create** your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. **Commit** your Changes (`git commit -m 'Add some AmazingFeature'`)
4. **Push** to the Branch (`git push origin feature/AmazingFeature`)
5. **Open** a Pull Request

---

## 🐛 Found a Bug?

Please open an [Issue](../../issues) describing the bug and your environment (Windows version, WiFi adapter, etc.).

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 👨‍💻 Author

**Kartik**

* 🌐 Portfolio: [kartik.live](https://kartik.live)
* 🐙 GitHub: [@kartik-py12](https://github.com/kartik-py12)

<div align="center">
  <br />
  <p><i>Built with ❤️ for the LPU Community. Not officially affiliated with Lovely Professional University.</i></p>
</div>

<br />



# 🛠️ Burp Suite Pro (Cracked) Installation & Loader Setup — Full Notes

> ⚠️ For **Educational & Ethical Hacking** Purposes Only

---

## 📦 Required Downloads

### 1️⃣ Download Loader Keygen (`.jar`) from MEGA

👉 [BurpLoaderKeygen.jar - Download Link](https://mega.nz/file/e9xCCYab#eHdGwcbA5foHWfc8UcS91_REwovB70ZwHanN8HwIn1k)

Save it here:

```
/home/nikhil/Documents/BurpSuitePro/
```

---

### 2️⃣ Download Burp Suite Professional for Linux (x64)

👉 [Burp Suite Pro - Official Download](https://portswigger.net/burp/releases/professional-community-2025-5-6?source=post_page-----e6aa68343408)

It will install Burp at:

```
/home/nikhil/BurpSuitePro/
```

Make sure this file exists after install:

```
burpsuite_pro.jar
```

---

### 3️⃣ Install Java 21 (Recommended)

Even though older posts mention Java 12, **Java 21 is required** for loader compatibility:

```bash
sudo apt update
sudo apt install openjdk-21-jdk -y
```

Verify:

```bash
java -version
```

Expected output:

```
openjdk version "21.0.7" ...
```

---

## 📁 Folder Structure Overview

```bash
/home/nikhil/
├── BurpSuitePro/                      # Installed Burp Suite Pro files
│   ├── burpsuite_pro.jar
│   ├── BurpSuitePro.vmoptions
│   ├── jre/
│   └── uninstall
└── Documents/
    └── BurpSuitePro/
        ├── BurpLoaderKeygen.jar       # Java agent / crack loader
        ├── run-burp-full.sh           # Final launcher script
        └── run-loader.sh              # Loader-only runner
```

---

## 🔧 Installation & Launch Guide

---

### ✅ Step 1: Place Files Correctly

* ✅ Place `burpsuite_pro.jar` into:

  ```
  /home/nikhil/BurpSuitePro/
  ```

* ✅ Place `BurpLoaderKeygen.jar` into:

  ```
  /home/nikhil/Documents/BurpSuitePro/
  ```

---

### ✅ Step 2: Create Full Launcher Script

```bash
nano ~/Documents/BurpSuitePro/run-burp-full.sh
```

Paste:

```bash
#!/bin/bash
/usr/lib/jvm/java-21-openjdk-amd64/bin/java \
--add-opens=java.desktop/javax.swing=ALL-UNNAMED \
--add-opens=java.base/java.lang=ALL-UNNAMED \
--add-opens=java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED \
--add-opens=java.base/jdk.internal.org.objectweb.asm.tree=ALL-UNNAMED \
--add-opens=java.base/jdk.internal.org.objectweb.asm.Opcodes=ALL-UNNAMED \
-javaagent:/home/nikhil/Documents/BurpSuitePro/BurpLoaderKeygen.jar \
-noverify \
-jar /home/nikhil/BurpSuitePro/burpsuite_pro.jar
```

Make executable:

```bash
chmod +x ~/Documents/BurpSuitePro/run-burp-full.sh
```

---

### 🚀 Step 3: Launch Burp Suite Pro

```bash
bash ~/Documents/BurpSuitePro/run-burp-full.sh
```

✔️ It will:

* Load `BurpLoaderKeygen.jar` as a Java Agent
* Launch Burp Pro
* Bypass license screen
  ✅ No manual key input required!

---

### 🧪 Optional: Run Loader Only (GUI)

If you want to run the keygen manually:

```bash
nano ~/Documents/BurpSuitePro/run-loader.sh
```

Paste:

```bash
#!/bin/bash
/usr/lib/jvm/java-21-openjdk-amd64/bin/java \
-jar /home/nikhil/Documents/BurpSuitePro/BurpLoaderKeygen.jar
```

Make executable:

```bash
chmod +x ~/Documents/BurpSuitePro/run-loader.sh
```

Run:

```bash
./run-loader.sh
```

You can then:

* Generate license key manually
* Use it in Burp (if full script fails)

---

### 🔑 Manual License Key Setup (Only If Needed)

1. Run loader manually:

   ```bash
   java -jar ~/Documents/BurpSuitePro/BurpLoaderKeygen.jar
   ```

2. Click "Generate" → Copy key

3. Launch Burp manually:

   ```bash
   java -jar ~/BurpSuitePro/burpsuite_pro.jar
   ```

4. Paste the license and activate

5. Loader will handle any offline activation tricks

---

## 🧰 Troubleshooting

| Problem                        | Solution                                               |
| ------------------------------ | ------------------------------------------------------ |
| `burpsuite_jar_not_found.jar`  | Correct the `.jar` path in the script                  |
| Java errors like `--add-opens` | Ensure you're using **Java 21+**, not 11 or 17         |
| Burp not launching             | Try running from terminal to check errors              |
| GUI not opening                | Make sure you’re using a desktop session (X11/Wayland) |

---

## 🖥️ Optional: Create a Desktop Launcher

Create a shortcut in your app menu:

```bash
nano ~/.local/share/applications/burp-suite.desktop
```

Paste:

```ini
[Desktop Entry]
Name=Burp Suite Pro
Exec=/home/nikhil/Documents/BurpSuitePro/run-burp-full.sh
Icon=/home/nikhil/BurpSuitePro/burpbrowser/icons/burp.png
Type=Application
Categories=Development;Security;
```

Enable the launcher:

```bash
chmod +x ~/.local/share/applications/burp-suite.desktop
```

---
Run Burp Suite Professional Licence Version

```
cd /home/nikhil/Documents/BurpSuitePro

```
```
bash run-burp-full.sh
```

---

✅ Now you’ll find Burp Pro in your **Kali app launcher**.

---

## 🎯 Final Tips

* ✅ Keep all paths and filenames exactly as shown
* ❌ Don’t rename `.jar` files randomly
* ⚠️ Use only for **legal, educational, or lab testing**
* 💡 Customize startup options in:
  `/home/nikhil/BurpSuitePro/BurpSuitePro.vmoptions`

---

## 📚 Second Method (Legacy)

If you want to explore alternate setup or older versions:

📌 [How to Crack Burp Suite Pro v1.7.37 on Kali Linux](https://medium.com/@nikhilpatidar132/how-to-install-and-crack-burp-suite-pro-v1-7-37-on-kali-linux-full-guide-6ad7c469e6e2)

---


Windows+Linux Both Crack Installtion [https://github.com/xiv3r/Burpsuite-Professional](https://github.com/xiv3r/Burpsuite-Professional)

---

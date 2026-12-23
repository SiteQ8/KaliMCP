# <img src="docs/about/mark.svg" width="36" height="36" alt="" align="center"> KaliMCP

<!-- film -->
![About ten seconds of KaliMCP on a machine without Kali: the server starts and names its 28 tools, writes the command of a practice target, and saves a report rated HIGH](docs/flow.gif)

Run Kali’s tools from a script or a language model.

**[How it works](https://siteq8.github.io/KaliMCP/)** | [بالعربية](#بالعربية)
<!-- /film -->

A small Python server puts 28 of them behind one address. Each is called by its name and answers in JSON. It is for training and for authorised tests. In the film it answers on a machine without Kali, so there is no scan in it.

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
docker run -d --name metasploitable -p 127.0.0.1:8082:80 \
  -p 127.0.0.1:2222:22 tleemcjr/metasploitable2

# Hackazon, name test@test.com, password test
docker run -d --name hackazon -p 127.0.0.1:8084:80 ianwijaya/hackazon
```

## Work on it

`python3 -m unittest discover tests` reads the command each tool would run, compares it with the one on the page, and runs none of them.

<!-- about -->
## In my textbook

<a href="https://cyberingulf.3li.info/"><img src="docs/about/books-en.webp" width="280" align="right" alt="The two books standing side by side, the English textbook in front and the Arabic reference behind it"></a>

Chapter 22 of my textbook, [Cybersecurity in the Gulf](https://cyberingulf.3li.info/), says that an agent should hold the least privilege its work needs. This server shows why, because it hands a model whatever it asks for. The permission in writing behind every test is where chapter 20 begins.

KaliMCP is the work of [Ali AlEnezi](https://3li.info), a senior security architect in Kuwait. [My other tools](https://github.3li.info/)

<br clear="both">

<div dir="rtl">

## بالعربية

<!-- film-ar -->
شغل أدوات Kali من برنامجك أو من نموذج لغوي.

**[شرحها](https://siteq8.github.io/KaliMCP/ar/)**
<!-- /film-ar -->

<a href="https://gulfcyber.3li.info/"><img src="docs/about/books-ar.webp" width="280" align="left" alt="الكتابان واقفان جنبا إلى جنب، المرجع العربي في الأمام والكتاب الإنجليزي خلفه"></a>

في الفصل 18 من كتابي [«المرجع الخليجي الشامل في الأمن السيبراني»](https://gulfcyber.3li.info/) أن كل فعل له أثر يمر بموافقة إنسان، وهذا الخادم يريك لماذا، فهو يعطي النموذج كل ما يطلبه، وأهداف التدريب الخمسة تكفي لبدء المختبر المنزلي الذي يشرحه الفصل 19.

&rlm;KaliMCP من عمل [علي العنزي](https://3li.info)، وهو مهندس وقيادي في أمن المعلومات في الكويت، و[هذه بقية أدواتي](https://github.3li.info/ar/).

<br clear="both">

</div>
<!-- /about -->

## License

MIT. See [LICENSE](LICENSE).

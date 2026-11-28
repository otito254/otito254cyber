I finished the Layover lab on Hack The Box.

Only SSH and RDP were open. RDP accepted the issued credentials, and the jumpbox account had wireshark and sudo rights. Capturing the open WiFi session for about 35 seconds produced a cleartext HTTP login for a portal user.

That login led to Craft CMS 5.9.8 authenticated RCE (CVE-2026-44011). A stored application secret decrypted an SSH password, and a root CUPS daemon with a world-writable socket gave local privilege escalation (CVE-2026-34990). I got root, then removed the sudoers rule and temporary scripts I created.

The lesson I keep coming back to: the first break was a credential sent over an open network. The later issues mattered because that secret leaked.

Full writeup, PoC, and report: [PORTFOLIO URL]

#HackTheBox #OffensiveSecurity #PenetrationTesting #CyberSecurity #LearningInPublic

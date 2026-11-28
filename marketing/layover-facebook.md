I wrapped up the Layover box on Hack The Box.

It started with two open ports, SSH and RDP. RDP was the way in. From the jumpbox I listened on an open WiFi network and caught a portal login sent in cleartext. That login opened up a Craft CMS vulnerability, a stored secret on the box unlocked SSH, and a root CUPS service was the last step to root.

Nothing here was one magic exploit. It was a chain of small mistakes, and the first one was sending a password over open WiFi.

I wrote up the full path, the commands, and the fixes: [PORTFOLIO URL]

What is the smallest misconfiguration you have seen turn into a full compromise?

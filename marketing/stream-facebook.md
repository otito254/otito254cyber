I wrapped up the Stream box on Hack The Box.

It started with a management page that anyone could reach. A memory dump from that page exposed database credentials. Those led to a data pipeline where a boarding-pass parser would happily follow references to local files. One of those files held a credential that also worked for SSH.

Once inside, the final step was a root job that ran a script from a folder another service could write to. I replaced that script temporarily, confirmed root, then put everything back.

What stood out: nobody forgot to patch one famous vulnerability. The box fell because several ordinary decisions trusted the layer before them.

Writeup and report: [PORTFOLIO URL]

Which misconfiguration do you see most often in real environments: exposed admin endpoints or reused service credentials?

# Security / Sécurité

Trusted LAN only. Do not forward DNS or HTTPS ports to the Internet. Sensor POSTs are not authenticated; Magic-Key is not verified. Admin Basic authentication requires ACER_ADMIN_PASSWORD and TLS. Use a unique password, restrict network access and protect certificates and environment files. The reference systemd service runs with elevated privileges; review before deployment. Never share raw dumps or generated Tcl files. Report vulnerabilities privately to the maintainer via GitHub if a private reporting channel is enabled; otherwise request a private contact without publishing exploit details.

Réseau local de confiance uniquement. Ne pas exposer les ports DNS/HTTPS sur Internet. Les mesures ne sont pas authentifiées. Protéger les secrets, les certificats et les sauvegardes. Signaler les vulnérabilités en privé si possible, sans publier de données sensibles.

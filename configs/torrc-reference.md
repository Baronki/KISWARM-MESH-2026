# Tor Hidden Service Configuration Reference

## OpenClaw (this server)
```
HiddenServiceDir /var/lib/tor/hidden_service/
HiddenServicePort 80 127.0.0.1:8080
```
External port 80 → Internal port 8080
Onion: tezgnblscuh6ckpvebiwyqbm2rjbmz3mvszljrbeqfewhyejgr4jf4yd.onion

## sah6
```
HiddenServiceDir /var/lib/tor/hermes_service/
HiddenServicePort 8081 127.0.0.1:8080
HiddenServicePort 8765 127.0.0.1:8765
```
Onion: vd2m3nkn6ozen74gffijkjewckz2w46tvkmitzopofgobndactznj2id.onion

## CRITICAL LESSON
HiddenServicePort maps EXTERNAL port to INTERNAL port.
To reach internal 8080, use EXTERNAL port 80 (not 8080).

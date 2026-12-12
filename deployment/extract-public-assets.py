#!/usr/bin/env python3
"""Extract only public visual assets from the verified desktop release."""
import hashlib, pathlib, re, sys, zipfile
archive=pathlib.Path(sys.argv[1])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=="94df5f47e1442e0904d3492d524e79c3e6e0ef7d399d179f762c0dca6b212218"
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    source=z.read("index.template.html").decode()
root=pathlib.Path("cloud-showroom")
logo=re.search(r'<img\b[^>]*class="dash-logo"[^>]*>',source)
assert logo
src=re.search(r'src="data:image/webp;base64,([A-Za-z0-9+/=]+)"',logo.group())
assert src
import base64
image=base64.b64decode(src.group(1),validate=True)
assert image[:4]==b'RIFF' and image[8:12]==b'WEBP'
(root/"vitocanvas-logo.webp").write_bytes(image)
styles=re.findall(r'<style(?:\s[^>]*)?>(.*?)</style>',source,re.S)
assert styles
# CSS only. No desktop HTML, JS, seed, owner data, or API endpoints are exported.
css="\n".join(styles)
assert not re.search(r'url\s*\(\s*["\']?(?:https?:|file:|/api/)',css,re.I)
(root/"desktop-signature.css").write_text(css,encoding="utf-8")
print("Extracted original logo and desktop CSS",len(image),len(css))

#!/usr/bin/env python3
"""Affiche les couches SWISSIMAGE et leurs dimensions temporelles WMS."""
import urllib.request
import xml.etree.ElementTree as ET

URL = "https://wms.geo.admin.ch/?SERVICE=WMS&REQUEST=GetCapabilities&VERSION=1.3.0"
request = urllib.request.Request(URL, headers={"User-Agent": "Sion1950Research/1.0"})
with urllib.request.urlopen(request, timeout=90) as response:
    root = ET.fromstring(response.read())

def local(tag):
    return tag.rsplit("}", 1)[-1]

for layer in (node for node in root.iter() if local(node.tag) == "Layer"):
    children = {local(child.tag): child for child in layer}
    name_node = children.get("Name")
    if name_node is None or "swissimage" not in (name_node.text or "").lower():
        continue
    print("COUCHE", name_node.text)
    title = children.get("Title")
    if title is not None:
        print("TITRE", title.text)
    for child in layer:
        if local(child.tag) == "Dimension":
            print("DIMENSION", child.attrib.get("name"), child.text)

"""Build a portable subscription extension. Inputs: Shadowrocket-Rules and ios_rule_script checkouts."""
import argparse
import ipaddress
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LOCAL = "/LeapMonth/Shadowrocket-Rules/refs/heads/main/"
EXTERNAL = "/blackmatrix7/ios_rule_script/master/rule/Shadowrocket/"


def lines(text):
    return [s.strip() for s in text.splitlines() if s.strip() and not s.lstrip().startswith("#")]


def section(text, name):
    return lines(text.split("[" + name + "]", 1)[1].split("\n[", 1)[0])


def convert(line):
    parts = line.split(",")
    if parts[0] == "IP-CIDR" and ipaddress.ip_network(parts[1]).version == 6:
        parts[0] = "IP-CIDR6"
    if parts[0] == "FINAL":
        parts[0] = "MATCH"
    if parts[0] not in {"IP-CIDR", "IP-CIDR6", "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD",
                        "AND", "MATCH", "GEOIP"}:
        raise ValueError("Unsupported: " + line)
    return ",".join(parts).replace("(PROTOCOL,", "(NETWORK,")


def build(source, upstream):
    conf = (source / "Shadowrocket.conf").read_text(encoding="utf8")
    groups, rules, providers = [], [], {}
    for line in section(conf, "Proxy Group"):
        name, spec = line.split(" = ")
        if name == "🚀 节点选择" or "policy-regex-filter=" in spec:
            continue
        kind, *items = spec.split(",")
        if kind != "select":
            raise ValueError(line)
        choices = [x for x in items if "=" not in x]
        for item in items:
            if item.startswith("policy-select-name="):
                first = item.split("=", 1)[1]
                choices.remove(first)
                choices.insert(0, first)
        groups.append(dict(name=name, type="select", proxies=choices))
    for line in section(conf, "Rule"):
        if not line.startswith(("RULE-SET,", "DOMAIN-SET,")):
            rules.append(convert(line))
            continue
        kind, url, policy = line.split(",")
        path = urlsplit(url).path
        if path.startswith(LOCAL):
            src = source / Path(path).name
        elif path.startswith(EXTERNAL):
            src = upstream / "rule/Shadowrocket" / path[len(EXTERNAL):]
        else:
            raise ValueError(url)
        key = "LM-" + src.stem
        payload = []
        for entry in lines(src.read_text(encoding="utf-8-sig")):
            if entry.startswith("USER-AGENT,"):
                continue
            if kind == "DOMAIN-SET":
                entry = "DOMAIN-SUFFIX," + entry[1:] if entry.startswith(".") else "DOMAIN," + entry
            payload.append(convert(entry))
        if not payload or key in providers:
            raise ValueError(key)
        providers[key] = dict(type="inline", behavior="classical", payload=payload)
        rules.append("RULE-SET," + key + "," + policy)
    js = (ROOT / "tools/template.js").read_text(encoding="utf8")
    for marker, value in [("__SERVICES__", groups), ("__PROVIDERS__", providers), ("__RULES__", rules)]:
        js = js.replace(marker, json.dumps(value, ensure_ascii=False, indent=2))
    (ROOT / "ClashVerge.js").write_text(js, encoding="utf8")
    print(len(providers), "providers,", sum(len(p["payload"]) for p in providers.values()), "entries,", len(rules), "rules")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("upstream", type=Path)
    args = parser.parse_args()
    build(args.source, args.upstream)

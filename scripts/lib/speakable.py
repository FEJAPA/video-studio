"""Turns written text into text a voice reads correctly: currency, percentages, hours and numbers become words.
Captions keep the written form; only the voice gets this version.
A job can add its own pronunciations in say.json next to the script, e.g. {"SQL": "ésse quê éle", "Vite": "vit"}."""
import json
import re
from pathlib import Path

try:
    from num2words import num2words
except ImportError:  # without num2words the text goes through unchanged
    num2words = None

FEMININE = r"(?=\s+(?:horas?|pessoas?|vezes|semanas?|coisas?|abas?|páginas?|palavras?|dicas?|perguntas?|fotos?|mensagens|tarefas?|ferramentas?|razões|formas?|etapas?|noites?|mulheres|empresas?)\b)"


def _num(n, pt, fem=False):
    s = num2words(n, lang="pt_BR" if pt else "en").replace(",", "")
    if pt and fem:
        s = re.sub(r"\bum\b", "uma", re.sub(r"\bdois\b", "duas", re.sub(r"entos\b", "entas", s)))
    return s


def _value(raw, pt):
    """'1.250,5' (pt) or '1,250.5' (en) -> int or float"""
    thousands, decimal = (".", ",") if pt else (",", ".")
    raw = raw.replace(thousands, "") if re.fullmatch(rf"\d{{1,3}}(?:\{thousands}\d{{3}})+(?:\{decimal}\d+)?", raw) else raw
    raw = raw.replace(decimal, ".")
    return float(raw) if "." in raw else int(raw)


def _money(m, pt):
    cur, v = m.group(1).upper(), _value(m.group(2), pt)
    reais = cur == "R$"
    one, many = (("real", "reais") if reais else ("dólar", "dólares")) if pt else (("real", "reais") if reais else ("dollar", "dollars"))
    whole, cents = int(v), round((v - int(v)) * 100)
    out = []
    if whole or not cents:
        joint = " de" if pt and whole >= 1_000_000 and whole % 1_000_000 == 0 else ""
        out.append(f"{_num(whole, pt)}{joint} {one if whole == 1 else many}")
    if cents:
        out.append(f"{_num(cents, pt)} {('centavo' if cents == 1 else 'centavos') if pt else ('cent' if cents == 1 else 'cents')}")
    return (" e " if pt else " and ").join(out)


def _hour(m, pt):
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    if not pt:
        return f"{_num(h, pt)}{' ' + _num(mi, pt) if mi else ' o clock'}"
    return f"{_num(h, pt, fem=True)} {'hora' if h == 1 else 'horas'}" if not mi else f"{_num(h, pt, fem=True)} e {_num(mi, pt)}"


def _sub(rx, fn, text, flags=0):
    """re.sub that leaves alone what only looks like a number: 3.12.4, 26.12.2026, 1,2,3."""
    def safe(m):
        try:
            return fn(m)
        except ValueError:
            return m.group(0)
    return re.sub(rx, safe, text, flags=flags)


def speakable(text, lang="pt-BR", say=None):
    pt = lang.lower().startswith("pt")
    for k, v in (say or {}).items():
        text = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", lambda _m, v=v: v, text)
    if num2words is None:
        return text
    n = r"\d+(?:[.,]\d+)*"
    text = _sub(rf"(R\$|US\$|\$)\s?({n})", lambda m: _money(m, pt), text, flags=re.I)
    text = _sub(r"\b([01]?\d|2[0-3])h([0-5]\d)?\b", lambda m: _hour(m, pt), text)
    text = _sub(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", lambda m: _hour(m, pt), text)
    text = _sub(rf"({n})\s?%", lambda m: f"{_num(_value(m.group(1), pt), pt)} {'por cento' if pt else 'percent'}", text)
    if pt:
        text = _sub(rf"\b({n})\b{FEMININE}", lambda m: _num(_value(m.group(1), pt), pt, fem=True), text)
    return _sub(rf"(?<![\w.,])({n})(?!\w)", lambda m: _num(_value(m.group(1), pt), pt), text)


def load_say(script):
    p = Path(script).with_name("say.json")
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}

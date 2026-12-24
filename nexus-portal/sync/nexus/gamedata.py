"""Reads names, texts and numbers straight from the game's own source files, with the German texts of the game."""
import json
import re
from functools import lru_cache
from pathlib import Path

STR = r'"((?:[^"\\]|\\.)*)"'


class Game:
    def __init__(self, project):
        self.root = Path(project)/'Unity'/'Assets'/'Nexus'
        self.de = {}
        for f in sorted((self.root/'Resources'/'Data'/'loc').glob('de_*.json')):
            for r in json.loads(f.read_text(encoding='utf-8-sig')).get('rows', []):
                self.de.setdefault(r['en'], r['de'])

    def german(self, text):
        return self.de.get(text, text)

    @lru_cache(None)
    def source(self, name):
        f = self.root/name
        return f.read_text(encoding='utf-8-sig') if f.exists() else ''

    @staticmethod
    def fields(text):
        """Name = value pairs of a C# initialiser, numbers as float."""
        out = {}
        for k, s, n in re.findall(r'(\w+)\s*=\s*(?:'+STR+r'|(-?[\d.]+)f?)', text):
            out[k] = float(n) if n else s
        for k, v in re.findall(r'(\w+)\s*=\s*\w+\.(\w+)', text):
            out.setdefault(k, v)
        return out

    @lru_cache(None)
    def guns(self):
        out = []
        for m in re.finditer(r'\bW\(new WeaponDef \{(.*?)\},\s*'+STR+r',\s*Rarity\.(\w+),\s*(\d+),\s*'+STR+r'\)', self.source('Core/Items.cs')):
            d = self.fields(m.group(1))
            d.update(Name=m.group(2), Rarity=m.group(3), Price=int(m.group(4)), Text=self.german(m.group(5)))
            out.append(d)
        return out

    @lru_cache(None)
    def items(self):
        """Everything registered with I(id, name, slot, rarity, price, text, model, a, b, c)."""
        out = []
        for m in re.finditer(r'\bI\('+STR+r',\s*'+STR+r',\s*Slot\.(\w+),\s*Rarity\.(\w+),\s*(\d+),\s*'+STR+r'([^;]*)\);', self.source('Core/Items.cs')):
            tail = re.sub(STR+r'|null', '', m.group(7))
            out.append(dict(Id=m.group(1), Name=self.german(m.group(2)), Slot=m.group(3), Rarity=m.group(4), Price=int(m.group(5)), Text=self.german(m.group(6)),
                            Values=[float(x) for x in re.findall(r'-?\d*\.?\d+', tail)]))
        return out

    @lru_cache(None)
    def powers(self):
        out = []
        for m in re.finditer(r'new PowerDef \{(.*?)\}', self.source('Core/Skills.cs')):
            d = self.fields(m.group(1))
            if 'Name' in d and 'Text' in d:
                d.update(Name=self.german(d['Name']), Text=self.german(d['Text']))
                out.append(d)
        return out

    @lru_cache(None)
    def bodies(self):
        """The beings of the pilots: id, name, height in metres, mass in kg."""
        out = []
        for m in re.finditer(r'Add\(new BodyPlan \{(.*?)\}\s*,', self.source('Core/Beings/Bodies.cs')):
            d = self.fields(m.group(1))
            if 'Id' in d and 'Name' in d:
                out.append(d)
        return out

    @lru_cache(None)
    def showroom(self):
        """Entries of the Atelier: model path -> (tab, name, text)."""
        t = self.source('Runtime/Play/Showroom.cs')
        out = {}
        for tab, name, model, text in re.findall(r'Add\(Tabs\[(\d)\],\s*'+STR+r',\s*'+STR+r',\s*'+STR, t):
            out[model] = (int(tab), self.german(name), self.german(text))
        for body, call in re.findall(r'in new\[\] \{(.*?)\}\)\s*(?:if \([^;]*?\)\s*)?Add\((Tabs\[\d\], n, "[a-z]+/"\+m)', t, re.S):
            tab, folder = re.match(r'Tabs\[(\d)\], n, "([a-z]+)/"', call).groups()
            for row in re.findall(r'\(('+STR+r',[^()]*)\)', body):
                w = re.findall(STR, row[0])
                if len(w) >= 2:
                    out[f'{folder}/{w[1]}'] = (int(tab), self.german(w[0]), self.german(w[2]) if len(w) > 2 else '')
        return out


RARITY = {'Common': 'Gewöhnlich', 'Uncommon': 'Ungewöhnlich', 'Rare': 'Selten', 'Epic': 'Episch', 'Legendary': 'Legendär', 'Mythic': 'Mythisch'}
FIRE = {'Semi': 'Einzelschuss', 'Auto': 'Dauerfeuer', 'Projectile': 'Fluggeschoss', 'Charge': 'Aufladen, dann ein Schuss'}
PATHS = {'Technology': 'Technik', 'Inner': 'Innere Energie', 'Mystic': 'Mystik'}

"""Baza činjenica: činjenice iz filtera korisnika i iz podataka o studiji, lijeku ili radu.
Jedna `Facts` kutija po stavci. Pravila čitaju vrijednosti (`v`) i oznake (`has`), a zaključke
upisuju kao nove oznake, nalepnice (badge), napomene i odjeljke u kojima se stavka prikazuje."""
from dataclasses import dataclass, field

LEVELS = {"low": 1, "medium": 2, "high": 3}
LEVEL_NAMES = {1: "low", 2: "medium", 3: "high"}


@dataclass
class Facts:
    values: dict = field(default_factory=dict)      # sirove činjenice (starost, pol, faza, ...)
    flags: set = field(default_factory=set)         # izvedene činjenice (starost_odgovara, ...)
    labels: list = field(default_factory=list)      # oznake uz stavku ("Genska terapija", ...)
    notes: list = field(default_factory=list)       # napomene uz stavku
    sections: dict = field(default_factory=dict)    # odjeljak -> nivo relevantnosti (1-3)
    bonus: int = 0                                   # sitno pojačanje za sortiranje (npr. oblik bolesti)
    hidden_in: set = field(default_factory=set)     # odjeljci iz kojih je stavka isključena

    def v(self, key, default=None):
        return self.values.get(key, default)

    def has(self, flag: str) -> bool:
        return flag in self.flags

    def add(self, flag: str) -> None:
        self.flags.add(flag)

    def label(self, text: str) -> None:
        if text not in self.labels:
            self.labels.append(text)

    def note(self, text: str) -> None:
        if text not in self.notes:
            self.notes.append(text)

    def show_in(self, section: str, level: str) -> None:
        """Stavka se prikazuje u odjeljku; više pravila uzima najviši nivo."""
        self.sections[section] = max(self.sections.get(section, 0), LEVELS[level])

    def hide_from(self, section: str) -> None:
        self.hidden_in.add(section)

    def cap_level(self, section: str, level: str) -> None:
        """Ograničava relevantnost odjeljka na najviše `level` (npr. studija bez oblika bolesti = srednja)."""
        if section in self.sections:
            self.sections[section] = min(self.sections[section], LEVELS[level])

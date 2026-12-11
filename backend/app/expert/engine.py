"""Mehanizam zaključivanja: ULANČAVANJE UNAPRIJED (forward chaining).

Pravila se primjenjuju na činjenice dok se ne prestanu pojavljivati nove. Svako pravilo se
primijeni najviše jednom po stavci. Zaključak jednog pravila (nova oznaka) može aktivirati
drugo pravilo (npr. P4 čeka P1, P2 i P3)."""


def forward_chain(rules, facts):
    """Vraća listu pravila koja su se aktivirala, redom aktiviranja."""
    ordered = sorted(rules, key=lambda r: -r.priority)   # viši prioritet prvi
    fired, fired_ids = [], set()
    changed = True
    while changed:                                        # ponavljaj dok ima novih zaključaka
        changed = False
        for rule in ordered:
            if rule.id in fired_ids:
                continue
            if rule.when(facts):
                rule.then(facts)
                fired.append(rule)
                fired_ids.add(rule.id)
                changed = True
    return fired

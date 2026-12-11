export default function About() {
  return (
    <div className="container">
      <h1 style={{ fontSize: "2.2rem" }}>O projektu</h1>
      <div className="card section">
        <p><strong>NeuReSearch</strong> (pretraga neuroloških istraživanja) je studentski projekat za predmet Savremene tehnologije, UDG, FIST, oblast neurologija.</p>
        <p>Aplikacija je informativna i ne daje medicinske savjete. O liječenju i učešću u kliničkoj studiji odlučite zajedno sa svojim ljekarom.</p>
      </div>
      <section className="section"><h2>Izvori podataka</h2>
        <ul>
          <li><strong>ClinicalTrials.gov</strong>: kliničke studije, uključujući lijekove dostupne prije odobrenja.</li>
          <li><strong>PubMed</strong>: naučni radovi, preporuke stručnjaka, pregledi i primjeri iz prakse.</li>
          <li><strong>Evropska agencija za lijekove (EMA)</strong>: lijekovi odobreni u Evropskoj uniji, lijekovi u razvoju za rijetke bolesti i pozitivna mišljenja koja čekaju odluku.</li>
          <li><strong>Wikimedia</strong>: broj pregleda članaka na Wikipediji, kao mjera interesovanja javnosti.</li>
        </ul>
        <p className="muted">Podaci se prikupljaju samo preko javnih API-ja i zvaničnih otvorenih podataka, bez blogova, foruma i društvenih mreža.</p>
      </section>
      <section className="section"><h2>Ažuriranje</h2><p>Podaci se prikupljaju jednom dnevno. Datum posljednjeg ažuriranja piše u podnožju svake stranice.</p></section>
      <section className="section"><h2>Prevod</h2><p>Nazivi, statusi i kategorije prevode se rječnikom, a naslovi i opisi mašinski. Mašinski prevod može imati manje greške; uz svaki stoji oznaka i link na original.</p></section>
      <section className="section"><h2>Šta se broji</h2><p>Pri svakoj pretrazi povećava se samo dnevni brojač pretraga za izabranu bolest. Ne bilježimo starost, pol, ulogu, IP adresu ni išta drugo. Ocjene korisnosti su anonimne i ne utiču na redoslijed rezultata.</p></section>
      <section className="section"><h2>Tim</h2><p>Studenti UDG FIST (imena članova tima se dodaju prije predaje).</p></section>
    </div>
  );
}

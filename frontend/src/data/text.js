// Sav tekst koji korisnik vidi je na crnogorskom. Stručni izrazi samo sitno, uz jednostavan naziv.
export const ROLES = [
  { id: "patient", label: "Pacijent" }, { id: "family", label: "Član porodice" },
  { id: "doctor", label: "Ljekar" }, { id: "student", label: "Student" },
];
export const AREAS = [
  { id: "me", label: "Crna Gora" }, { id: "region", label: "Region" },
  { id: "europe", label: "Evropa" }, { id: "world", label: "Cijeli svijet" },
];
export const INTERESTS = [
  { id: "new_approved", label: "Novo odobreno liječenje", hint: "Lijekovi i terapije nedavno odobreni u Evropskoj uniji" },
  { id: "investigational", label: "Liječenje koje se ispituje", hint: "Nove terapije u kasnoj fazi ispitivanja" },
  { id: "participation", label: "Studije u koje se možete uključiti", hint: "Ispitivanja koja sada primaju učesnike" },
  { id: "knowledge", label: "Nova saznanja", hint: "Najnovija istraživanja i preporuke stručnjaka" },
  { id: "practice", label: "Primjeri iz prakse", hint: "Kako je liječenje djelovalo kod pojedinih pacijenata" },
];
export const CATEGORIES = [
  { id: "drugs", label: "Lijekovi", hint: "Tablete, injekcije i infuzije", icon: "Pill" },
  { id: "biologics", label: "Ciljani biološki lijekovi", hint: "Antitijela koja djeluju direktno na uzrok bolesti ili na imuni sistem", icon: "FlaskConical" },
  { id: "gene-cell", label: "Genske i ćelijske terapije", hint: "Liječenje koje ispravlja ili „utišava“ gen, ili koristi ćelije", icon: "Dna" },
  { id: "neuromodulation", label: "Stimulacija mozga i nerava", hint: "Uređaji koji impulsima ili ultrazvukom utiču na rad nervnog sistema", icon: "Zap" },
  { id: "procedures", label: "Procedure i zahvati", hint: "Postupci u bolnici, npr. ugradnja stimulatora ili uklanjanje krvnog ugruška", icon: "Stethoscope" },
  { id: "rehab", label: "Rehabilitacija i vježbe", hint: "Fizikalna, govorna i kognitivna terapija", icon: "Dumbbell" },
  { id: "digital", label: "Digitalne terapije", hint: "Aplikacije, video-igre i virtuelna stvarnost kao dio liječenja", icon: "Smartphone" },
  { id: "nutrition", label: "Ishrana i dodaci", hint: "Posebna ishrana i dodaci ishrani", icon: "Apple" },
];
export const PHASES = [
  { id: "PHASE1", label: "rani počeci", tech: "faza 1" }, { id: "PHASE2", label: "provjera djelovanja", tech: "faza 2" },
  { id: "PHASE3", label: "velika ispitivanja", tech: "faza 3" }, { id: "PHASE4", label: "nakon odobrenja", tech: "faza 4" },
];
export const START = [{ id: "now", label: "prima učesnike sada" }, { id: "soon", label: "uskoro počinje" }];
export const NOVELTY = [{ id: "30d", label: "posljednjih 30 dana" }, { id: "3m", label: "posljednja 3 mjeseca" }, { id: "1y", label: "posljednju godinu dana" }];
export const SOURCE_TYPES = [
  { id: "guideline", label: "preporuke stručnjaka", tech: "smjernice" },
  { id: "meta-analysis", label: "pregledi više studija", tech: "meta-analize" },
  { id: "rct", label: "uporedna ispitivanja", tech: "randomizovane studije" },
  { id: "case-report", label: "primjeri iz prakse", tech: "" },
  { id: "preprint", label: "najnoviji radovi prije recenzije", tech: "preprinti" },
];
export const COUNTRIES = {
  region: [["Montenegro", "Crna Gora"], ["Serbia", "Srbija"], ["Croatia", "Hrvatska"], ["Bosnia and Herzegovina", "Bosna i Hercegovina"],
    ["Slovenia", "Slovenija"], ["North Macedonia", "Sjeverna Makedonija"], ["Albania", "Albanija"], ["Kosovo", "Kosovo"]],
  europe: [["Austria", "Austrija"], ["Belgium", "Belgija"], ["Bulgaria", "Bugarska"], ["Czechia", "Češka"], ["Denmark", "Danska"],
    ["Finland", "Finska"], ["France", "Francuska"], ["Germany", "Njemačka"], ["Greece", "Grčka"], ["Hungary", "Mađarska"],
    ["Ireland", "Irska"], ["Italy", "Italija"], ["Netherlands", "Holandija"], ["Norway", "Norveška"], ["Poland", "Poljska"],
    ["Portugal", "Portugal"], ["Romania", "Rumunija"], ["Spain", "Španija"], ["Sweden", "Švedska"], ["Switzerland", "Švicarska"],
    ["Turkey", "Turska"], ["United Kingdom", "Ujedinjeno Kraljevstvo"]],
};
export const DISCLAIMER = "NeuReSearch je informativni alat i ne daje medicinske savjete. O liječenju i učešću u kliničkoj studiji odlučite zajedno sa svojim ljekarom.";

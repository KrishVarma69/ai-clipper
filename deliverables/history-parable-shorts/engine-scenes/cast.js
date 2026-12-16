// cast.js: Infinite IQ in Antarctica (Endurance, 1914-16). One signature colour each.
export const MAX = { top: 'hoodie', color: '#d64a33', head: 'none' };                                          // you: red hoodie (stowaway)
export const NED = { top: 'trench', color: '#3a5a7a', head: 'beanie', headColor: '#d9a530', kid: true };          // cabin boy: navy coat, yellow beanie
export const ARCHIE = { top: 'trench', color: '#c8b088', head: 'none' };                                         // sponsor's son: camel coat (+ striped scarf)
export const SHACK = { top: 'trench', color: '#2a2a30', head: 'cap', headColor: '#2a2a30' };                      // Shackleton
export const CREW = { top: 'trench', color: '#5a4a3a', head: 'beanie', headColor: '#4a4a54' };
export const PLAIN = { top: 'none', head: 'none' };
export const CAST = { max: MAX, ned: NED, archie: ARCHIE, shack: SHACK, crew: CREW, plain: PLAIN,
  rufus: NED, livia: ARCHIE, marcus: SHACK, town: CREW, servant: CREW, tommaso: NED, lorenzo: ARCHIE, galeno: SHACK, bianca: NED, sailor: CREW, pip: NED, reggie: ARCHIE, nora: NED, finn: NED, steward: CREW, lookout: CREW, roman: PLAIN, leo: NED, mia: NED, nana: SHACK };
// Parable: South Pole race 1911
export const SCOTT = { top: 'trench', color: '#1f2d52', head: 'cap', headColor: '#e8e4da' };    // Royal Navy blue, white cap
export const AMUND = { top: 'trench', color: '#8a6238', head: 'hood', headColor: '#d8c4a0' };   // Inuit-style fur parka
export const BRIT = { top: 'trench', color: '#3a4560', head: 'beanie', headColor: '#6a6a74' };
export const NORSK = { top: 'trench', color: '#7a5a38', head: 'hood', headColor: '#c8b490' };
Object.assign(CAST, { scott: SCOTT, amund: AMUND, brit: BRIT, norsk: NORSK });

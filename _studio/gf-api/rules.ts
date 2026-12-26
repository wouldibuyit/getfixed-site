// Ranking rules shared by the Get Fixed API.
// trades where unlicensed work is dangerous: shown without a confirmed licence only when we haven't been able to check yet
// (never when the register shows an expired, cancelled or suspended licence), clearly labelled
export const HIGH_RISK = ["electrician", "gasfitter", "plumber", "aircon-tech", "pest-controller", "builder"];
// a sponsored spot needs a strong score as well as passing every check (about the top three-quarters of passing tradies)
export const SPONSOR_MIN = 75;
export const SOFT_GATES = ["Licence not yet confirmed", "Business registration not confirmed"];
// a business only fills a gap if its name shows it really does this trade
export const DOES: Record<string, RegExp> = {
  waterproofer: /waterproof|shower|leak/i, tiler: /til(e|ing)/i, carpenter: /carpent|joiner|timber/i, handyman: /handy|maintenance|repair|odd ?job|renovat/i,
  landscaper: /garden|landscap|lawn|yard/i, arborist: /tree|arbor/i, cleaner: /clean/i, removalist: /remov|moving|movers/i, "rubbish-removal": /rubbish|waste|junk|skip/i,
  "pool-tech": /pool|swim/i, flooring: /floor|sanding/i, "blinds-installer": /blind|curtain|shutter/i, stonemason: /stone|marble|granite/i, painter: /paint/i,
  plasterer: /plaster/i, glazier: /glass|glaz|window/i, locksmith: /lock/i, fencer: /fenc/i, "garage-door-tech": /garage|door/i, "mould-specialist": /mou?ld/i,
  "appliance-tech": /appliance/i, "antenna-tech": /antenna|tv|aerial/i, "av-installer": /audio|av\b|theatre|sound|tv/i, "damp-specialist": /damp/i,
  "interior-designer": /interior|design/i, architect: /architect/i, draftsperson: /draft|design/i, "pool-certifier": /pool|certif|compliance/i,
  plumber: /plumb|drain|gas|pipe|hot water/i, electrician: /electric|sparky|power|lighting|switchboard/i, gasfitter: /gas|plumb/i,
  "aircon-tech": /air ?con|cooling|heating|hvac|refrigerat|climate/i, "pest-controller": /pest|termite/i, builder: /build|construct|renovat/i,
  "gutter-cleaner": /gutter/i, "kitchen-installer": /kitchen|joinery|cabinet/i, "structural-engineer": /engineer/i,
};

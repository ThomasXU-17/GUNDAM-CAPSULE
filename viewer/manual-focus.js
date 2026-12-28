// Centre of the corresponding illustration in the concatenated step strips,
// measured from the top as a percentage of the original height. Multiple
// operations may share one drawing, especially inferred service operations.
// These are viewport cues only. The Japanese originals remain unmodified.
export const panels = {
  A01:[18,18,21,43,49,73,74,74,74],
  A02:[14,34,45,47,81,81],
  A03:[13,13,45,82,82,82],
  A04:[19,53,82,82,82],
  A05:[23,70,70],
  A06:[50,50,50,50,50,50,50,50,50,50],
  A07:[26,74],
  A08:[50,50],
  A09:[16,22,49],
  A10:[52,52,52],
  A11:[34,80,42],
  A12:[50,50,50,50],
  A13:[34,75],
  A14:[50,50],
  A15:[26,26,75,75],
  A16:[18,18,48,48,83],
  // Installed helmet demonstrations share the finished drawing, as in M36.
  A17:[24,...Array(16).fill(65)],
  F01:[35,66,66,66,75,75,75,75,75,75],
  F02:[50],
  F03:[24,72,24,72],
  F04:[50,50,50,50],
  F05:[19,19,19,62,19,19,19,62,73,73],
  F06:[29,29,35,44,44],
  F07:[50,50],
  F08:[41,19,27,69],
  F09:[50],
  F10:[24,24],
  F11:[24,68,68],
  F12:[24],
  C01:[78,78],
  C02:[13,30,47,67,89,89],
  C03:[11,11,28,28,48,62,62,77],
  C04:[18,67,44,89],
  C05:[30,17,32,41],
  C06:[15,15,15,15,28,48,48],
  C07:[15,15,47,75],
  C08:[11,11,43,72],
  C09:[26,26,73,73],
  C10:[35,35,35,35,35],
  C11:[59,59],
  C12:[42,73,73],
  C13:[23,23,31,70,70,70,70,70,70,70],
  M01:[18,36,36,36,60,60,82,82,82],
  M02:[50,50,50],
  // Spread the arms, seat the red post and close both sides. The lower
  // three drawings show the separate pull, rotate and return for each link.
  M03:[16,16,39,39,39,79,82,82,79,82,82],
  M04:[19,51,83,83],
  M05:[43,43,43],
  M06:[48],
  M07:[19,24,47,19,19,19,19,19,67,89,89],
  M08:[10,24,24,24,39,39,39,54,78,93],
  M09:[15,15,36,36,85],
  M10:[31,77,31,77],
  M11:[26,74],
  M12:[28,28],
  M13:[15,15,17,43,43,43,43,47,47,47],
  M14:[27,27,74,74],
  M15:[34,70],
  M16:[41,25,25,41,58,65,41,25,25,41,58,65],
  M17:[50,50,50,50],
  M18:[38],
  M19:[41,41,53,63,63,63,69,69,41,41,53,63,63,63,69,69],
  M20:[31,31,76,76],
  M21:[24,24,73],
  M22:[50,50],
  M23:[23,66,66],
  M24:[12,12,12,27,29,46,46,46,46,67,67,67],
  // Shots 6–7 inspect the hatch pivot. The hatch stays on the carrier.
  M25:[13,13,13,33,33,16,16,33,33,33,33,58,86],
  // The lower drawing shows the first inward swing. The cheeks stay
  // partly open until the visor enters in the next strip.
  M26:[10,10,34,68,68,87,90],
  M27:[19,53,56,56,82],
  M28:[50,50],
  M29:[17,49,52,89],
  M30:[10,25,41,58,75,91],
  M31:[24,24,73],
  M32:[14,27,49,62,87],
  M33:[27,73],
  M34:[25,25,73,73],
  M35:[31],
  M36:[18,...Array(23).fill(82)]
};

const completed = {
  A09:78,A16:84,A17:65,F06:82,F11:68,F12:64,
  C03:91,C05:80,C06:78,C07:91,C08:88,C09:74,C10:78,C13:69,
  M09:90,M12:75,M13:82,M14:82,M16:84,M19:87,M23:69,M24:86,M35:79,M36:82
};

export function focusRow(step,number,done) {
  if (step.packet) return (panels[step.id]?.[0] || 30)/100;
  const index = step.activity ? Math.abs(step.sequence[number])-1 :
    step.actions[number]?.origin ?? number;
  const final = done && !step.taking && completed[step.id];
  return (final || panels[step.id]?.[index] || 0)/100;
}

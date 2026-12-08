export function money(value) {
  if (value === null || value === undefined) return "-";
  return `${Number(value).toFixed(2)} EUR`;
}

export function text(value) {
  return value === null || value === undefined || value === "" ? "-" : value;
}

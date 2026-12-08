import { useState } from "react";

const MONTHS = [
  ["01", "januar"],
  ["02", "februar"],
  ["03", "marec"],
  ["04", "april"],
  ["05", "maj"],
  ["06", "junij"],
  ["07", "julij"],
  ["08", "avgust"],
  ["09", "september"],
  ["10", "oktober"],
  ["11", "november"],
  ["12", "december"],
];

function years() {
  const start = new Date().getFullYear();
  return Array.from({ length: 16 }, (_, index) => String(start + index));
}

function daysInMonth(year, month) {
  if (!year || !month) return 31;
  return new Date(Number(year), Number(month), 0).getDate();
}

export default function DateSelect({ label, onChange }) {
  const [year, setYear] = useState("");
  const [month, setMonth] = useState("");
  const [day, setDay] = useState("");
  const dayCount = daysInMonth(year, month);

  function change(nextYear, nextMonth, nextDay) {
    const maxDay = daysInMonth(nextYear, nextMonth);
    const safeDay = nextDay && Number(nextDay) > maxDay
      ? String(maxDay).padStart(2, "0")
      : nextDay;
    setYear(nextYear);
    setMonth(nextMonth);
    setDay(safeDay);
    if (nextYear && nextMonth && safeDay) {
      onChange(`${nextYear}-${nextMonth}-${safeDay}`);
      return;
    }
    onChange("");
  }

  return (
    <fieldset className="date-select">
      <legend className="label">{label}</legend>
      <div>
        <select className="input" value={day} onChange={(event) => change(year, month, event.target.value)}>
          <option value="">Dan</option>
          {Array.from({ length: dayCount }, (_, index) => {
            const number = String(index + 1).padStart(2, "0");
            return <option key={number} value={number}>{index + 1}</option>;
          })}
        </select>
        <select className="input" value={month} onChange={(event) => change(year, event.target.value, day)}>
          <option value="">Mesec</option>
          {MONTHS.map(([number, name]) => (
            <option key={number} value={number}>{name}</option>
          ))}
        </select>
        <select className="input" value={year} onChange={(event) => change(event.target.value, month, day)}>
          <option value="">Leto</option>
          {years().map((item) => (
            <option key={item} value={item}>{item}</option>
          ))}
        </select>
      </div>
    </fieldset>
  );
}

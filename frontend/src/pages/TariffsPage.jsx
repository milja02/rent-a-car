import { useEffect, useState } from "react";
import { get } from "../api/client";
import { money } from "../format";

export default function TariffsPage({ onError }) {
  const [rows, setRows] = useState(null);

  useEffect(() => {
    get("/tariffs?page_size=100").then((data) => setRows(data.results)).catch(onError);
  }, []);

  if (!rows) return <p className="subtitle">Nalaganje...</p>;
  if (!rows.length) return <p className="subtitle">Ni podatkov.</p>;

  return (
    <table className="table">
      <thead>
        <tr>
          <th>Kategorija</th>
          <th>Cena na dan</th>
          <th>Zamudnina na uro</th>
          <th>Cena goriva na liter</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.category}>
            <td>{row.category}</td>
            <td>{money(row.daily_price)}</td>
            <td>{money(row.late_fee_per_hour)}</td>
            <td>{money(row.fuel_price_per_liter)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

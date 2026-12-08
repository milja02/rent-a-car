import { useEffect, useState } from "react";
import { get, post } from "../api/client";
import { readUserId } from "../api/session";
import Badge from "../components/Badge";
import { money } from "../format";

export default function ReservationsPage({ token, onError }) {
  const [rows, setRows] = useState(null);

  function load() {
    get(`/customers/${readUserId(token)}/reservations?page_size=100`)
      .then((data) => setRows(data.results))
      .catch(onError);
  }

  useEffect(load, []);

  async function act(id, action) {
    try {
      await post(`/reservations/${id}/${action}`);
      load();
    } catch (error) {
      onError(error);
    }
  }

  if (!rows) return <p className="subtitle">Nalaganje...</p>;
  if (!rows.length) return <p className="subtitle">Ni podatkov.</p>;

  return (
    <table className="table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Vozilo</th>
          <th>Kategorija</th>
          <th>Prevzem</th>
          <th>Vrnitev</th>
          <th>Poslovalnica</th>
          <th>Cena</th>
          <th>Status</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id}>
            <td>{row.id}</td>
            <td>{row.vehicle_id}</td>
            <td>{row.category}</td>
            <td>{row.pickup_on}</td>
            <td>{row.return_on}</td>
            <td>{row.pickup_branch}</td>
            <td>{money(row.quoted_price)}</td>
            <td><Badge status={row.status} /></td>
            <td>
              <div className="actions">
                {row.status === "created" && (
                  <button className="btn btn-primary" onClick={() => act(row.id, "confirm")}>
                    Potrdi
                  </button>
                )}
                {(row.status === "created" || row.status === "confirmed") && (
                  <button className="btn" onClick={() => act(row.id, "cancel")}>
                    Prekliči
                  </button>
                )}
              </div>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

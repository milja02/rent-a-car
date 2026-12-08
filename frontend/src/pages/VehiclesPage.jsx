import { useEffect, useState } from "react";
import { get, post } from "../api/client";
import { readUserId } from "../api/session";
import Badge from "../components/Badge";
import TextField from "../components/TextField";
import { text } from "../format";

export default function VehiclesPage({ token, onError, onReserved }) {
  const [rows, setRows] = useState(null);
  const [vehicle, setVehicle] = useState(null);
  const [pickupOn, setPickupOn] = useState("");
  const [returnOn, setReturnOn] = useState("");
  const [branch, setBranch] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    get("/vehicles?page_size=100").then((data) => setRows(data.results)).catch(onError);
  }, []);

  function select(row) {
    setVehicle(row);
    setBranch(row.branch || "");
  }

  async function onSubmit(event) {
    event.preventDefault();
    setBusy(true);
    try {
      await post("/reservations", {
        customer_id: readUserId(token),
        vehicle_id: vehicle.id,
        category: vehicle.category,
        pickup_on: pickupOn,
        return_on: returnOn,
        pickup_branch: branch,
      });
      onReserved();
    } catch (error) {
      onError(error);
    } finally {
      setBusy(false);
    }
  }

  if (!rows) return <p className="subtitle">Nalaganje...</p>;
  if (!rows.length) return <p className="subtitle">Ni podatkov.</p>;

  return (
    <>
      <table className="table">
        <thead>
          <tr>
            <th>Registrska št.</th>
            <th>Znamka</th>
            <th>Model</th>
            <th>Letnik</th>
            <th>Kategorija</th>
            <th>Gorivo</th>
            <th>Poslovalnica</th>
            <th>Status</th>
            <th>Prevoženi km</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id}>
              <td>{row.plate_number}</td>
              <td>{row.make}</td>
              <td>{row.model}</td>
              <td>{row.year}</td>
              <td>{row.category}</td>
              <td>{row.fuel_type}</td>
              <td>{text(row.branch)}</td>
              <td><Badge status={row.status} /></td>
              <td>{text(row.odometer_km)}</td>
              <td>
                {row.status === "available" && (
                  <button className="btn btn-primary" onClick={() => select(row)}>
                    Rezerviraj
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {vehicle && (
        <form className="form" onSubmit={onSubmit}>
          <p className="subtitle">
            Rezervacija: {vehicle.make} {vehicle.model} ({vehicle.plate_number})
          </p>
          <div>
            <label className="label" htmlFor="pickup_on">
              Prevzem
            </label>
            <input
              id="pickup_on"
              className="input"
              type="date"
              value={pickupOn}
              onChange={(event) => setPickupOn(event.target.value)}
              required
            />
          </div>
          <div>
            <label className="label" htmlFor="return_on">
              Vrnitev
            </label>
            <input
              id="return_on"
              className="input"
              type="date"
              value={returnOn}
              onChange={(event) => setReturnOn(event.target.value)}
              required
            />
          </div>
          <TextField label="Poslovalnica" value={branch} onChange={setBranch} />
          <div className="actions">
            <button className="btn btn-primary" type="submit" disabled={busy}>
              Rezerviraj
            </button>
            <button className="btn" type="button" onClick={() => setVehicle(null)}>
              Zapri
            </button>
          </div>
        </form>
      )}
    </>
  );
}

import { useState } from "react";
import { post } from "../api/client";
import TextField from "../components/TextField";
import DateSelect from "../components/DateSelect";

const emptyForm = {
  first_name: "",
  last_name: "",
  email: "",
  phone: "",
  licence_number: "",
  licence_expires_on: "",
  role: "customer",
  password: "",
};

export default function RegisterPage({ onSuccess, onLogin, onError }) {
  const [form, setForm] = useState(emptyForm);
  const [busy, setBusy] = useState(false);

  function setField(key, value) {
    setForm({ ...form, [key]: value });
  }

  async function onSubmit(event) {
    event.preventDefault();
    setBusy(true);
    try {
      await post("/customers", form);
      onSuccess(form.email);
    } catch (error) {
      onError(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="form" onSubmit={onSubmit}>
      <p className="subtitle">Registracija</p>
      <TextField label="Ime" value={form.first_name} onChange={(value) => setField("first_name", value)} />
      <TextField label="Priimek" value={form.last_name} onChange={(value) => setField("last_name", value)} />
      <TextField label="Email" type="email" value={form.email} onChange={(value) => setField("email", value)} />
      <TextField label="Telefon" value={form.phone} onChange={(value) => setField("phone", value)} />
      <TextField label="Številka vozniškega dovoljenja" value={form.licence_number} onChange={(value) => setField("licence_number", value)} />
      <DateSelect
        label="Dovoljenje velja do"
        value={form.licence_expires_on}
        onChange={(value) => setField("licence_expires_on", value)}
      />
      <div>
        <label className="label" htmlFor="role">
          Vloga
        </label>
        <select
          id="role"
          className="input"
          value={form.role}
          onChange={(event) => setField("role", event.target.value)}
        >
          <option value="customer">customer</option>
          <option value="employee">employee</option>
        </select>
      </div>
      <TextField label="Geslo" type="password" value={form.password} onChange={(value) => setField("password", value)} />
      <button className="btn btn-primary" type="submit" disabled={busy}>
        Registriraj se
      </button>
      <button className="btn-link" type="button" onClick={onLogin}>
        Že imam račun
      </button>
    </form>
  );
}

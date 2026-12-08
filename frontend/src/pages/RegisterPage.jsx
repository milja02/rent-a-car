import { useState } from "react";
import { post } from "../api/client";
import TextField from "../components/TextField";

const emptyForm = {
  name: "",
  email: "",
  phone: "",
  licence_number: "",
  licence_expires_on: "",
  role: "customer",
  password: "",
};

export default function RegisterPage({ onSuccess, onLogin, onError }) {
  const [form, setForm] = useState(emptyForm);

  function setField(key, value) {
    setForm({ ...form, [key]: value });
  }

  async function onSubmit(event) {
    event.preventDefault();
    try {
      await post("/customers", form);
      onSuccess(form.email);
    } catch (error) {
      onError(error);
    }
  }

  return (
    <form onSubmit={onSubmit}>
      <p>Registracija</p>
      <TextField label="Ime" value={form.name} onChange={(value) => setField("name", value)} />
      <TextField label="Email" value={form.email} onChange={(value) => setField("email", value)} />
      <TextField label="Telefon" value={form.phone} onChange={(value) => setField("phone", value)} />
      <TextField label="Broj dozvole" value={form.licence_number} onChange={(value) => setField("licence_number", value)} />
      <TextField
        label="Dozvola važi do"
        value={form.licence_expires_on}
        placeholder="2028-05-01"
        onChange={(value) => setField("licence_expires_on", value)}
      />
      <label>
        Uloga
        <select value={form.role} onChange={(event) => setField("role", event.target.value)}>
          <option value="customer">customer</option>
          <option value="employee">employee</option>
        </select>
      </label>
      <TextField label="Lozinka" type="password" value={form.password} onChange={(value) => setField("password", value)} />
      <button type="submit">Registruj se</button>
      <button className="link" type="button" onClick={onLogin}>
        Već imam nalog
      </button>
    </form>
  );
}

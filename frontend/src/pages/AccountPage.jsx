import { clearToken, readName } from "../api/session";

export default function AccountPage({ token, onLogout }) {
  function logout() {
    clearToken();
    onLogout();
  }

  return (
    <>
      <p>Prijavljen: {readName(token)}</p>
      <button onClick={logout}>Odjavi se</button>
    </>
  );
}

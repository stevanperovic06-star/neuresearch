import { Link } from "react-router-dom";

// „Neu" (500), „Re" cijan (700), „Search" gradijent cijan -> ljubičasta (700): da se ime ne čita kao „neural search".
export default function Logo() {
  return <Link to="/" className="logo" aria-label="NeuReSearch, početna">Neu<span className="re">Re</span><span className="search">Search</span></Link>;
}

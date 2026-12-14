import { NavLink, Outlet, useLocation } from "react-router-dom";
import { motion, useReducedMotion } from "motion/react";
import Logo from "./Logo.jsx";
import Footer from "./Footer.jsx";
import ServerWaking from "./ServerWaking.jsx";
import { NeuroTransition } from "./anim/NeuroLoader.jsx";

const LINKS = [["/pretraga", "Pretraga"], ["/bolesti", "Bolesti"], ["/kako-radi", "Kako radi"], ["/o-projektu", "O projektu"]];

export default function Layout() {
  const { pathname } = useLocation();
  const reduce = useReducedMotion();
  return (
    <>
      <header className="nav">
        <div className="nav-inner">
          <Logo />
          <nav className="nav-links" aria-label="Glavna navigacija">
            {LINKS.map(([to, label]) => <NavLink key={to} to={to} className={({ isActive }) => (isActive ? "active" : "")}>{label}</NavLink>)}
          </nav>
        </div>
      </header>
      <ServerWaking />
      <NeuroTransition trigger={pathname} />
      {/* prelaz između stranica: fade + pomak 12 px */}
      <motion.main key={pathname} initial={reduce ? false : { opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.25 }}>
        <Outlet />
      </motion.main>
      <Footer />
    </>
  );
}

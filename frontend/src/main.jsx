import { StrictMode, Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route, useLocation } from "react-router-dom";
import { useEffect } from "react";
import "./styles/tokens.css";
import "./styles/app.css";
import Layout from "./components/Layout.jsx";
import NeuroLoader from "./components/anim/NeuroLoader.jsx";

const Home = lazy(() => import("./pages/Home.jsx"));
const Search = lazy(() => import("./pages/Search.jsx"));
const Results = lazy(() => import("./pages/Results.jsx"));
const StudyDetail = lazy(() => import("./pages/StudyDetail.jsx"));
const Diseases = lazy(() => import("./pages/Diseases.jsx"));
const Disease = lazy(() => import("./pages/Disease.jsx"));
const HowItWorks = lazy(() => import("./pages/HowItWorks.jsx"));
const About = lazy(() => import("./pages/About.jsx"));

function ScrollTop() {
  const { pathname } = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);
  return null;
}

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <ScrollTop />
      <Suspense fallback={<NeuroLoader label="Učitavanje…" />}>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<Home />} />
            <Route path="/pretraga" element={<Search />} />
            <Route path="/rezultati" element={<Results />} />
            <Route path="/studija/:nctId" element={<StudyDetail />} />
            <Route path="/bolesti" element={<Diseases />} />
            <Route path="/bolest/:slug" element={<Disease />} />
            <Route path="/kako-radi" element={<HowItWorks />} />
            <Route path="/o-projektu" element={<About />} />
            <Route path="*" element={<div className="container"><h1>Stranica nije pronađena</h1></div>} />
          </Route>
        </Routes>
      </Suspense>
    </BrowserRouter>
  </StrictMode>
);

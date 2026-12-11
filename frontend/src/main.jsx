import React from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import "./styles/tokens.css";
import App from "./pages/Home.jsx";
import ServerWaking from "./components/ServerWaking.jsx";

createRoot(document.getElementById("root")).render(
  <BrowserRouter>
    <ServerWaking />
    <Routes>
      <Route path="*" element={<App />} />
    </Routes>
  </BrowserRouter>
);

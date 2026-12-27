import { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const START = { standard_make: "Volkswagen", standard_model: "Golf", vehicle_condition: "USED", year_of_registration: 2017,
  mileage: 30000, standard_colour: "Blue", body_type: "Hatchback", fuel_type: "Petrol", crossover_car_and_van: false };

export default function App() {
  const [options, setOptions] = useState(null);
  const [car, setCar] = useState(START);
  const [price, setPrice] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    fetch(`${API}/options`).then((r) => r.json()).then(setOptions)
      .catch(() => setError("Could not reach the server. Wait a minute and refresh."));
  }, []);

  const set = (key, value) => {
    setPrice(null);
    setCar((c) => ({ ...c, [key]: value, ...(key === "standard_make" && { standard_model: options.models[value][0] }) }));
  };

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setError(""); setPrice(null);
    try {
      const res = await fetch(`${API}/predict`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(car) });
      if (!res.ok) throw new Error();
      setPrice((await res.json()).price);
    } catch {
      setError("Prediction failed. Check the details and try again.");
    }
    setBusy(false);
  }

  const select = (label, key, list) => (
    <label>{label}
      <select value={car[key]} onChange={(e) => set(key, e.target.value)}>
        {list.map((v) => <option key={v}>{v}</option>)}
      </select>
    </label>
  );
  const number = (label, key, min, max) => (
    <label>{label}
      <input type="number" required min={min} max={max} value={car[key]}
        onChange={(e) => set(key, e.target.value === "" ? "" : Number(e.target.value))} />
    </label>
  );

  return (
    <main>
      <h1>Car Price Predictor</h1>
      <p>Estimates the advertised price of a UK vehicle, based on adverts from 2020.</p>
      {!options ? <p>{error || "Waking the server, this can take about a minute…"}</p> : (
        <form onSubmit={submit}>
          {select("Make", "standard_make", Object.keys(options.models))}
          {select("Model", "standard_model", options.models[car.standard_make])}
          {select("Condition", "vehicle_condition", ["USED", "NEW"])}
          {number("Registration year", "year_of_registration", 1950, 2020)}
          {number("Mileage", "mileage", 0, 500000)}
          {select("Colour", "standard_colour", options.colours)}
          {select("Body type", "body_type", options.body_types)}
          {select("Fuel type", "fuel_type", options.fuel_types)}
          <label className="check">
            <input type="checkbox" checked={car.crossover_car_and_van} onChange={(e) => set("crossover_car_and_van", e.target.checked)} />
            Car-derived van / crossover
          </label>
          <button disabled={busy}>{busy ? "Estimating…" : "Estimate price"}</button>
        </form>
      )}
      {price !== null && <output>£{price.toLocaleString("en-GB")}</output>}
      {options && error && <p role="alert">{error}</p>}
    </main>
  );
}

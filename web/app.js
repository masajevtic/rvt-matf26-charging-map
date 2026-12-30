// The page doesn't know where the API is: it comes from the address, ?api=http://...
const API_URL = new URLSearchParams(location.search).get("api");
const SERBIA_CENTER = [44.0165, 21.0059];  //centar srbije

const status = document.querySelector("#status");

// The map of Serbia, with OpenStreetMap tiles. The markers go into one group, so they are easy to clear.

const map = L.map("map").setView(SERBIA_CENTER, 7);   //zumirano 7 puta
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);
const markers = L.layerGroup().addTo(map);

// TODO: the popup for one charger: naziv, adresa, grad i poštanski broj, broj priključaka, verifikovan, ID.
//       Write "N/A" when a value is missing. Use textContent, not innerHTML: the text comes from OCM.
// const popupFor = (charger) => { ... };

const orNa = (value) => (value  === undefinded || value === null || value === "") ? "N/A" : value);

const popupFor = (charger) => {
const popup = document.createElement("div");
const rows = [
  ["Naziv", orNa(charger.AddressInfo.Title)],
  ["Adresa", orNa(charger.AddressInfo.AddressLine1)],
  ["Grad", orNa(charger.AddressInfo.Town)],
  ["Broj priključaka", orNa(charger.NumberOfPoints)],
  ["Verifikovan", orNa(charger.DateLastVerified)],
  ["ID", orNa(charger.ID)],
];
for (const [label, value] of rows) {
  const row = document.createElement("div");
  row.textContent = `${label}: ${value}`;
  popup.appendChild(row);
}
return popup;
};
// TODO: one marker per charger, L.marker([latitude, longitude]).bindPopup(...).addTo(markers),
//       zoom the map to them (map.fitBounds) and write "Prikazano N punjača" into status.

const showChargers = (data) => {
  markers.clearLayers();
  for (const charger of data.chargers) {
    L.marker([charger.latitude, charger.longitude]).bindPopup(popupFor(charger)).addTo(markers);
  }
  if (data.count > 0) {
    map.fitBounds(data.chargers.map((charger) => [charger.latitude, charger.longitude]), { padding: [40, 40] });
  }
  status.textContent = `Prikazano ${data.count} punjača`;
};

const loadChargers = async (town) => {
  // TODO: GET `${API_URL}/chargers?town=...` with fetch, then showChargers(...) with the answer
  status.textContent = "Učitavanje punjača...";
  const response = await fetch(`${API_URL}/chargers?${new URLSearchParams({ town })}`);
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error);
  }
  showChargers(data);
};

document.querySelector("#search").addEventListener("submit", (event) => {
  event.preventDefault();
  loadChargers(document.querySelector("#town").value).catch((error) => {
    status.textContent = `Greška: ${error.message}. Detalji su u konzoli browsera.`;
  });
});

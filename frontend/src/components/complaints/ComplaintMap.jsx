import React, { useEffect } from "react";
import { MapContainer, Marker, Popup, TileLayer, useMap, useMapEvents } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { StatusBadge } from "../ui/Badge";

// Fix default marker icon paths for Vite bundling
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});

function LocationClickHandler({ onSelect }) {
  useMapEvents({
    click(e) {
      if (onSelect) {
        onSelect({
          lat: Number(e.latlng.lat.toFixed(6)),
          lng: Number(e.latlng.lng.toFixed(6)),
        });
      }
    },
  });
  return null;
}

function RecenterMap({ center }) {
  const map = useMap();
  useEffect(() => {
    if (center && center[0] && center[1]) {
      map.setView(center, map.getZoom());
    }
  }, [center, map]);
  return null;
}

export function ComplaintLocationPicker({ latitude, longitude, onChange, height = "280px" }) {
  const lat = latitude ? Number(latitude) : 19.076;
  const lng = longitude ? Number(longitude) : 72.8777;
  const center = [lat, lng];

  return (
    <div className="overflow-hidden rounded-lg border border-slate-300" style={{ height }}>
      <MapContainer center={center} zoom={13} style={{ height: "100%", width: "100%" }}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <RecenterMap center={center} />
        <LocationClickHandler onSelect={onChange} />
        {latitude && longitude && <Marker position={[Number(latitude), Number(longitude)]} />}
      </MapContainer>
    </div>
  );
}

export function ComplaintMapOverview({ markers = [], height = "460px", onMarkerClick }) {
  const defaultCenter =
    markers.length > 0
      ? [markers[0].latitude, markers[0].longitude]
      : [19.076, 72.8777];

  return (
    <div className="overflow-hidden rounded-lg border border-slate-200" style={{ height }}>
      <MapContainer center={defaultCenter} zoom={12} style={{ height: "100%", width: "100%" }}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {markers.map((m) => (
          <Marker key={m.id} position={[m.latitude, m.longitude]}>
            <Popup>
              <div className="min-w-[180px] space-y-1.5 text-xs">
                <p className="font-bold text-civic-navy">{m.reference_number}</p>
                <p className="font-medium text-slate-900">{m.title}</p>
                <p className="text-slate-500">
                  {m.category_name} • {m.ward_name}
                </p>
                <StatusBadge status={m.status} />
                {onMarkerClick && (
                  <button
                    type="button"
                    onClick={() => onMarkerClick(m.id)}
                    className="mt-1 block text-civic-navy underline"
                  >
                    View Details
                  </button>
                )}
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}

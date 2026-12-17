import "@testing-library/jest-dom";
import React from "react";
import { vi } from "vitest";

// Mock ResizeObserver for Recharts in JSDOM
global.ResizeObserver = class ResizeObserver {
  observe() {}
  unobserve() {}
  disconnect() {}
};

// Mock Leaflet map components cleanly for JSDOM unit tests
vi.mock("react-leaflet", () => ({
  MapContainer: ({ children }) =>
    React.createElement("div", { "data-testid": "leaflet-map" }, children),
  TileLayer: () => null,
  Marker: () => React.createElement("div", { "data-testid": "leaflet-marker" }),
  Popup: ({ children }) => React.createElement("div", null, children),
  useMap: () => ({ setView: vi.fn(), getZoom: () => 12 }),
  useMapEvents: () => null,
}));

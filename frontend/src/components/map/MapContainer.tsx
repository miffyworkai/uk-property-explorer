"use client";

import { useCallback, useRef, useState } from "react";
import Map, {
  Marker,
  Popup,
  NavigationControl,
  GeolocateControl,
  MapRef,
  ViewStateChangeEvent,
} from "react-map-gl/mapbox";
import "mapbox-gl/dist/mapbox-gl.css";
import { usePropertyMapPoints } from "@/hooks/useProperties";
import { PropertyMapPoint } from "@/lib/types";
import { UK_CENTER, PROPERTY_TYPE_LABELS } from "@/lib/constants";
import { formatPrice } from "@/lib/formatters";
import { Home, X } from "lucide-react";
import Link from "next/link";

const MAPBOX_TOKEN = process.env.NEXT_PUBLIC_MAPBOX_TOKEN || "";

interface MapContainerProps {
  initialCenter?: { lat: number; lng: number; zoom?: number };
  onBoundsChange?: (bounds: {
    min_lat: number;
    min_lng: number;
    max_lat: number;
    max_lng: number;
  }) => void;
  selectedPropertyId?: number | null;
  className?: string;
}

export function MapContainer({
  initialCenter,
  onBoundsChange,
  selectedPropertyId,
  className = "",
}: MapContainerProps) {
  const mapRef = useRef<MapRef>(null);
  const [viewState, setViewState] = useState({
    latitude: initialCenter?.lat ?? UK_CENTER.lat,
    longitude: initialCenter?.lng ?? UK_CENTER.lng,
    zoom: initialCenter?.zoom ?? UK_CENTER.zoom,
  });
  const [bounds, setBounds] = useState<{
    min_lat: number;
    min_lng: number;
    max_lat: number;
    max_lng: number;
  } | null>(null);
  const [popupProperty, setPopupProperty] = useState<PropertyMapPoint | null>(
    null,
  );

  const { data: mapPoints } = usePropertyMapPoints(
    bounds && viewState.zoom >= 12 ? bounds : null,
  );

  const handleMoveEnd = useCallback(
    (evt: ViewStateChangeEvent) => {
      setViewState(evt.viewState);
      const map = mapRef.current?.getMap();
      if (!map) return;

      const b = map.getBounds();
      if (!b) return;

      const newBounds = {
        min_lat: b.getSouth(),
        min_lng: b.getWest(),
        max_lat: b.getNorth(),
        max_lng: b.getEast(),
      };
      setBounds(newBounds);
      onBoundsChange?.(newBounds);
    },
    [onBoundsChange],
  );

  const flyTo = useCallback(
    (lat: number, lng: number, zoom = 15) => {
      mapRef.current?.flyTo({
        center: [lng, lat],
        zoom,
        duration: 1500,
      });
    },
    [],
  );

  if (!MAPBOX_TOKEN) {
    return (
      <div
        className={`flex items-center justify-center bg-gray-100 text-gray-500 ${className}`}
      >
        <div className="text-center p-8">
          <p className="text-lg font-medium">Map Unavailable</p>
          <p className="text-sm mt-1">
            Set NEXT_PUBLIC_MAPBOX_TOKEN in .env.local to enable the map.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className={`relative ${className}`}>
      <Map
        ref={mapRef}
        {...viewState}
        onMove={(evt) => setViewState(evt.viewState)}
        onMoveEnd={handleMoveEnd}
        mapboxAccessToken={MAPBOX_TOKEN}
        mapStyle="mapbox://styles/mapbox/light-v11"
        style={{ width: "100%", height: "100%" }}
        maxBounds={[
          [-10.5, 49.5],
          [2.5, 61],
        ]}
      >
        <NavigationControl position="top-right" />
        <GeolocateControl position="top-right" />

        {viewState.zoom >= 12 &&
          mapPoints?.map((point) => (
            <Marker
              key={point.id}
              latitude={point.lat}
              longitude={point.lng}
              anchor="bottom"
              onClick={(e) => {
                e.originalEvent.stopPropagation();
                setPopupProperty(point);
              }}
            >
              <div
                className={`w-3 h-3 rounded-full border-2 border-white shadow-md cursor-pointer transition-transform hover:scale-150 ${
                  selectedPropertyId === point.id
                    ? "bg-blue-600 scale-150"
                    : "bg-red-500"
                }`}
              />
            </Marker>
          ))}

        {popupProperty && (
          <Popup
            latitude={popupProperty.lat}
            longitude={popupProperty.lng}
            anchor="bottom"
            offset={12}
            closeOnClick={false}
            onClose={() => setPopupProperty(null)}
          >
            <div className="p-3 max-w-[250px]">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-1.5 text-xs text-gray-500 mb-1">
                  <Home className="w-3 h-3" />
                  {popupProperty.property_type &&
                    PROPERTY_TYPE_LABELS[popupProperty.property_type]}
                </div>
                <button
                  onClick={() => setPopupProperty(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <X className="w-3.5 h-3.5" />
                </button>
              </div>
              <p className="text-sm font-medium text-gray-900 leading-snug">
                {popupProperty.full_address}
              </p>
              {popupProperty.postcode && (
                <p className="text-xs text-gray-500 mt-1">
                  {popupProperty.postcode}
                </p>
              )}
              <Link
                href={`/properties/${popupProperty.id}`}
                className="inline-block mt-2 text-xs text-blue-600 hover:text-blue-800 font-medium"
              >
                View details
              </Link>
            </div>
          </Popup>
        )}
      </Map>

      {viewState.zoom < 12 && (
        <div className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-white/90 backdrop-blur-sm text-gray-600 text-sm px-4 py-2 rounded-full shadow-md">
          Zoom in to see property markers
        </div>
      )}
    </div>
  );
}

export { type MapContainerProps };

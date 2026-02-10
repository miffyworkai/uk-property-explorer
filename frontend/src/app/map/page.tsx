"use client";

import { useState, useCallback, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { SearchBar } from "@/components/search/SearchBar";
import { MapContainer } from "@/components/map/MapContainer";
import { PropertyCard } from "@/components/property/PropertyCard";
import { usePropertyMapPoints } from "@/hooks/useProperties";
import { PropertyMapPoint } from "@/lib/types";
import { PROPERTY_TYPE_LABELS } from "@/lib/constants";
import { MapSkeleton } from "@/components/ui/Skeleton";
import { List, Map as MapIcon, Filter } from "lucide-react";

function MapContent() {
  const searchParams = useSearchParams();
  const [bounds, setBounds] = useState<{
    min_lat: number;
    min_lng: number;
    max_lat: number;
    max_lng: number;
  } | null>(null);
  const [showList, setShowList] = useState(false);
  const [propertyTypeFilter, setPropertyTypeFilter] = useState<string>("");
  const [selectedId, setSelectedId] = useState<number | null>(null);

  const { data: mapPoints, isLoading } = usePropertyMapPoints(
    bounds
      ? { ...bounds, property_type: propertyTypeFilter || undefined }
      : null,
  );

  const handleBoundsChange = useCallback(
    (newBounds: {
      min_lat: number;
      min_lng: number;
      max_lat: number;
      max_lng: number;
    }) => {
      setBounds(newBounds);
    },
    [],
  );

  return (
    <div className="h-[calc(100vh-4rem)] flex flex-col">
      {/* Top bar */}
      <div className="flex items-center gap-3 p-3 bg-white border-b border-gray-200">
        <div className="flex-1 max-w-md">
          <SearchBar placeholder="Search to zoom to location..." size="sm" />
        </div>

        <select
          value={propertyTypeFilter}
          onChange={(e) => setPropertyTypeFilter(e.target.value)}
          className="text-sm border border-gray-200 rounded-lg px-3 py-2 bg-white text-gray-700"
        >
          <option value="">All types</option>
          {Object.entries(PROPERTY_TYPE_LABELS).map(([key, label]) => (
            <option key={key} value={key}>
              {label}
            </option>
          ))}
        </select>

        <button
          onClick={() => setShowList(!showList)}
          className={`flex items-center gap-1.5 px-3 py-2 text-sm rounded-lg border transition-colors ${
            showList
              ? "bg-blue-50 border-blue-200 text-blue-700"
              : "bg-white border-gray-200 text-gray-600 hover:bg-gray-50"
          }`}
        >
          <List className="w-4 h-4" />
          List
        </button>
      </div>

      {/* Map + optional sidebar */}
      <div className="flex-1 flex overflow-hidden">
        {showList && (
          <div className="w-80 border-r border-gray-200 bg-white overflow-y-auto">
            <div className="p-3 border-b border-gray-100">
              <p className="text-xs text-gray-500 font-medium">
                {mapPoints?.length ?? 0} properties in view
              </p>
            </div>
            <div className="divide-y divide-gray-100">
              {mapPoints?.slice(0, 50).map((point) => (
                <button
                  key={point.id}
                  onClick={() => setSelectedId(point.id)}
                  className={`w-full text-left p-3 hover:bg-gray-50 transition-colors ${
                    selectedId === point.id ? "bg-blue-50" : ""
                  }`}
                >
                  <p className="text-sm font-medium text-gray-900 leading-snug">
                    {point.full_address}
                  </p>
                  <div className="flex items-center gap-2 mt-1">
                    {point.postcode && (
                      <span className="text-xs text-gray-500">
                        {point.postcode}
                      </span>
                    )}
                    {point.property_type && (
                      <span className="text-xs bg-gray-100 text-gray-600 px-1.5 py-0.5 rounded">
                        {PROPERTY_TYPE_LABELS[point.property_type]}
                      </span>
                    )}
                  </div>
                </button>
              ))}
              {!mapPoints?.length && !isLoading && (
                <div className="p-4 text-sm text-gray-400 text-center">
                  Zoom in to see properties
                </div>
              )}
            </div>
          </div>
        )}

        <div className="flex-1">
          <MapContainer
            onBoundsChange={handleBoundsChange}
            selectedPropertyId={selectedId}
            className="h-full w-full"
          />
        </div>
      </div>
    </div>
  );
}

export default function MapPage() {
  return (
    <Suspense fallback={<MapSkeleton />}>
      <MapContent />
    </Suspense>
  );
}

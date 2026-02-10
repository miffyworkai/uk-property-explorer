"use client";

import { useSearchParams, useRouter } from "next/navigation";
import { Suspense, useCallback } from "react";
import { SearchBar } from "@/components/search/SearchBar";
import { PropertyCard } from "@/components/property/PropertyCard";
import { Pagination } from "@/components/ui/Pagination";
import { PropertyCardSkeleton } from "@/components/ui/Skeleton";
import { usePropertySearch } from "@/hooks/useProperties";
import { PROPERTY_TYPE_LABELS } from "@/lib/constants";
import { SlidersHorizontal } from "lucide-react";

function PropertySearchContent() {
  const searchParams = useSearchParams();
  const router = useRouter();

  const postcode = searchParams.get("postcode") || undefined;
  const q = searchParams.get("q") || undefined;
  const town = searchParams.get("town") || undefined;
  const page = parseInt(searchParams.get("page") || "1");
  const propertyType = searchParams.get("property_type") || undefined;

  const { data, isLoading, error } = usePropertySearch({
    q,
    postcode,
    town,
    page,
    page_size: 24,
    property_type: propertyType,
  });

  const updateParams = useCallback(
    (updates: Record<string, string | undefined>) => {
      const params = new URLSearchParams(searchParams.toString());
      Object.entries(updates).forEach(([key, value]) => {
        if (value) {
          params.set(key, value);
        } else {
          params.delete(key);
        }
      });
      // Reset to page 1 when filters change
      if (!updates.page) {
        params.set("page", "1");
      }
      router.push(`/properties?${params.toString()}`);
    },
    [searchParams, router],
  );

  const handlePageChange = useCallback(
    (newPage: number) => {
      updateParams({ page: String(newPage) });
    },
    [updateParams],
  );

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-4">
          Property Search
        </h1>
        <SearchBar />
      </div>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3 mb-6 p-3 bg-white border border-gray-200 rounded-xl">
        <SlidersHorizontal className="w-4 h-4 text-gray-400" />
        <select
          value={propertyType || ""}
          onChange={(e) =>
            updateParams({ property_type: e.target.value || undefined })
          }
          className="text-sm border border-gray-200 rounded-lg px-3 py-1.5 bg-white text-gray-700"
        >
          <option value="">All property types</option>
          {Object.entries(PROPERTY_TYPE_LABELS).map(([key, label]) => (
            <option key={key} value={key}>
              {label}
            </option>
          ))}
        </select>

        {(propertyType || postcode || town || q) && (
          <div className="flex items-center gap-2 ml-auto">
            {postcode && (
              <span className="text-xs bg-blue-50 text-blue-700 px-2 py-1 rounded-full">
                Postcode: {postcode}
              </span>
            )}
            {town && (
              <span className="text-xs bg-blue-50 text-blue-700 px-2 py-1 rounded-full">
                Town: {town}
              </span>
            )}
            {q && (
              <span className="text-xs bg-blue-50 text-blue-700 px-2 py-1 rounded-full">
                Search: {q}
              </span>
            )}
            <button
              onClick={() => router.push("/properties")}
              className="text-xs text-gray-500 hover:text-gray-700 underline"
            >
              Clear all
            </button>
          </div>
        )}
      </div>

      {/* Loading */}
      {isLoading && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <PropertyCardSkeleton key={i} />
          ))}
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="text-center py-12">
          <p className="text-red-500 font-medium">
            Error loading properties
          </p>
          <p className="text-sm text-gray-500 mt-1">
            Please try again or adjust your search.
          </p>
        </div>
      )}

      {/* Results */}
      {data && (
        <>
          <div className="flex items-center justify-between mb-4">
            <p className="text-sm text-gray-500">
              {data.total.toLocaleString()} properties found
              {postcode ? ` near ${postcode}` : ""}
              {town ? ` in ${town}` : ""}
            </p>
            <p className="text-sm text-gray-400">
              Page {data.page} of {data.total_pages}
            </p>
          </div>

          {data.items.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {data.items.map((property) => (
                <PropertyCard key={property.id} property={property} />
              ))}
            </div>
          ) : (
            <div className="text-center py-16 text-gray-500">
              <p className="text-lg font-medium">No properties found</p>
              <p className="text-sm mt-1">
                Try a different search term or adjust your filters.
              </p>
            </div>
          )}

          <Pagination
            page={data.page}
            totalPages={data.total_pages}
            onPageChange={handlePageChange}
          />
        </>
      )}

      {!data && !isLoading && !error && (
        <div className="text-center py-16 text-gray-500">
          <p className="text-lg font-medium">Search for properties</p>
          <p className="text-sm mt-1">
            Enter a postcode, address, or area name above.
          </p>
        </div>
      )}
    </div>
  );
}

export default function PropertiesPage() {
  return (
    <Suspense
      fallback={
        <div className="max-w-7xl mx-auto px-4 py-8">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {Array.from({ length: 6 }).map((_, i) => (
              <PropertyCardSkeleton key={i} />
            ))}
          </div>
        </div>
      }
    >
      <PropertySearchContent />
    </Suspense>
  );
}

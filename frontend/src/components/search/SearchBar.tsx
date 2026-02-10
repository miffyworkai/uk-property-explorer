"use client";

import { useState, useCallback } from "react";
import { Search, MapPin, Building2, Landmark } from "lucide-react";
import { useDebounce } from "@/hooks/useDebounce";
import { searchApi } from "@/lib/api";
import { useQuery } from "@tanstack/react-query";
import type { SearchResult } from "@/lib/types";
import { useRouter } from "next/navigation";

const TYPE_ICONS = {
  postcode: MapPin,
  property: Building2,
  area: Landmark,
} as const;

interface SearchBarProps {
  className?: string;
  placeholder?: string;
  size?: "default" | "large" | "sm";
  onResultSelect?: (result: SearchResult) => void;
}

export function SearchBar({
  className = "",
  placeholder = "Search by postcode, address, or area...",
  size = "default",
  onResultSelect,
}: SearchBarProps) {
  const [query, setQuery] = useState("");
  const [isOpen, setIsOpen] = useState(false);
  const debouncedQuery = useDebounce(query, 300);
  const router = useRouter();

  const { data: results } = useQuery({
    queryKey: ["search", debouncedQuery],
    queryFn: () => searchApi.search(debouncedQuery),
    enabled: debouncedQuery.length >= 2,
  });

  const handleSelect = useCallback(
    (result: SearchResult) => {
      setIsOpen(false);
      setQuery("");
      if (onResultSelect) {
        onResultSelect(result);
        return;
      }
      switch (result.type) {
        case "property":
          router.push(`/properties/${result.id}`);
          break;
        case "postcode":
          router.push(`/properties?postcode=${result.id}`);
          break;
        case "area":
          router.push(`/area/${result.id}`);
          break;
      }
    },
    [router, onResultSelect],
  );

  return (
    <div className={`relative ${className}`}>
      <div className="relative">
        <Search
          className={`absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 ${size === "large" ? "w-5 h-5" : "w-4 h-4"}`}
        />
        <input
          type="text"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          onBlur={() => setTimeout(() => setIsOpen(false), 200)}
          placeholder={placeholder}
          className={`w-full bg-white border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-colors ${
            size === "large"
              ? "pl-11 pr-4 py-3.5 text-lg"
              : size === "sm"
                ? "pl-8 pr-3 py-1.5 text-xs"
                : "pl-9 pr-4 py-2 text-sm"
          }`}
        />
      </div>
      {isOpen && results && results.length > 0 && (
        <div className="absolute top-full left-0 right-0 mt-1 bg-white border border-gray-200 rounded-lg shadow-lg z-50 max-h-80 overflow-y-auto">
          {results.map((result) => {
            const Icon = TYPE_ICONS[result.type];
            return (
              <button
                key={`${result.type}-${result.id}`}
                onClick={() => handleSelect(result)}
                className="w-full flex items-center gap-3 px-4 py-3 hover:bg-gray-50 text-left transition-colors"
              >
                <Icon className="w-4 h-4 text-gray-400 shrink-0" />
                <div className="min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {result.label}
                  </p>
                  {result.description && (
                    <p className="text-xs text-gray-500 truncate">
                      {result.description}
                    </p>
                  )}
                </div>
                <span className="ml-auto text-xs text-gray-400 capitalize shrink-0">
                  {result.type}
                </span>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}
